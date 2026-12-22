#!/usr/bin/env python3
"""Episode 4 Misteri Jam 12 Desa Sei Rotan:
'Jejak Kaki Raksasa di Sawah Pak Darto'

41 shot mengikuti 16 chunk VO Bagian A (bobot tabel placeholder
naskah +-106 dtk; timeline.json di folder script menimpa bobot
bila nama cocok >= separuh, atau urutan bobot bila jumlah shot
sama). Framing patokan Bebek + 8qsUSELeDh4: vertikal 9:16,
tubuh UTUH tidak terpotong, wajah terbaca shot medium, kamera
kata pemicu (jejak/sandal/belut/ember/mangkuk/pintu air disebut
= close-up cepat besar 70-100% frame, sudut CU tidak diulang),
kamera rendah dolly/pan/orbit pelan terbatas lalu BERHENTI
(gerak selesai di 75% shot), hard cut. Shot pembuka ruang aman
teks 'EPISODE 4' 0-3 dtk sepertiga atas (teks dari captions
Bagian A).

Gerak halus WAJIB: pose tegas terbaca, transisi smootherstep
0,45 dtk via G.gerak_pose_halus / fungsi gerak_* gaya_asalmula
terbaru, TIDAK patah-patah. JALAN MELANGKAH NYATA (pengguna
21 Des 13:30): kaki bergantian terangkat-menapak lutut menekuk
~1 langkah/dtk, maju root sebanding langkah (0,55 m/langkah,
fase dari jarak tempuh), posisi+fase kontinu antar-shot
se-adegan (anak 02a->02b->03a->04b, Darto magrib 06a->06b,
bayangan 07c->07d->08a, anak sandal 14c->15b), BUKAN
bergeser/meluncur. Sandal papan ikut kaki (sebelah papan
terangkat-menapak bergantian mengikuti fase langkah).
Tertawa (13:31): mulut berlubang + lidah TANPA gigi TANPA
blush, KEDUA tangan ke atas menjulang terlihat, perut
bergoyang, kepala goyang. Kaget mulut kecil. Dialog mulut ikut
envelope VO asli (Bima chunk03, Darto chunk09), narasi Bodi
mulut tertutup. Belut menggelepar hidup (badan S berayun,
kepala mendongak), daun padi/pisang + riak air bergerak,
hanya bangunan diam.

Cacat still diperbaiki di animasi: bayangan besar 07c/07d
siluet terbaca lampu belakang, sudut barat-daya rendah beda
dari magrib 06a tenggara; reveal 08a kepala Darto UTUH ruang
atas; mangkuk 12c/13a rendah tidak menutupi wajah Bu Sari
(Sari di sisi timur wajah utuh); jejak basah 16b close-up
besar kilau terbaca; pocong 04a sekilas lebih jelas (lebih
dekat, melompat di rumpun padi, tidak menutupi anak);
penduduk latar nyasar disembunyikan (hanya cast); malam aset
jelas cahaya ke wajah, langit bergradasi; anti-tembus
terkunci, air satu-satunya pengecualian; jilbab Sari/ngaji2
bentuk pertama bawah lemas (rig dunia bersama); pria celana
panjang, wanita rok motif (rig dunia bersama).

Mode:
  blender -b <blend> --python animasi.py -- render S E OUT [samples] [lebar]
  blender -b <blend> --python animasi.py -- qa OUT SAMPLES LEBAR FRAME...
  blender -b <blend> --python animasi.py -- audit
  blender -b <blend> --python animasi.py -- total
gaya_asalmula.py + aset_episode2.py + aset_episode4.py dicari
di folder script, folder induk, lalu ~/workspace/desa-tetap
[/horor-sei-rotan]. HE4 dibangun in-memory via builder bila
belum ada di blend (slim dari dunia bersama; sumber tidak
disimpan).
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
import aset_episode4 as A4

FPS = 24
scene = bpy.context.scene
scene.render.engine = 'CYCLES'
scene.cycles.use_adaptive_sampling = True
scene.cycles.adaptive_threshold = 0.05
scene.cycles.use_denoising = True
scene.cycles.max_bounces = 3
scene.cycles.transparent_max_bounces = 4
scene.render.use_persistent_data = False
scene.view_settings.view_transform = 'Standard'
scene.render.fps = FPS

# PERBAIKAN 22 Des 17:28 WIB (pengguna menonton final:
# "rigging terlihat, banyak garis hitam, jejak kaki mengambang"):
# 1) HE4 selalu dibangun ulang dari builder terbaru (jejak pipih
#    tenggelam di hamparan lumpur pematang, jejak basah rata tanah).
A4.build()
# 2) Slim lama masih memakai stick lengan/kaki SATU tabung + Hook;
#    Hook meledak jadi garis hitam panjang melintasi frame saat root
#    karakter berpindah (itulah rigging/garis hitam di final).
#    Ganti semua stick cast dengan stick_sendi dua ruas polos
#    gaya_asalmula terbaru (tanpa Hook, tanpa bola sendi).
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
                    if base == pangkal_n:
                        pangkal = c
                    elif base == pivot_n:
                        pivot = c
                if not pangkal or not pivot:
                    continue
                lama = [c for c in pangkal.children
                        if c.name.split('.')[0] == jenis + "_stick"]
                if not lama:
                    continue
                for o in lama:
                    bpy.data.objects.remove(o, do_unlink=True)
                if jenis == "lengan":
                    G.stick_sendi("lengan_stick", pangkal, pivot,
                                  -0.14 if berjilbab else 0.03, -0.56,
                                  0.027, 0.024, x_atas=0.0,
                                  x_bawah=0.02 * sx)
                else:
                    G.stick_sendi("kaki_stick", pangkal, pivot,
                                  0.02, -0.545, 0.028, 0.025)
                diganti += 1
    # sisa stick ber-Hook di luar cast AM_ (pocong/kuntilanak)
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
                G.stick_sendi('lengan_stick', pangkal, pivot, 0.03, -0.56,
                              0.027, 0.024, x_bawah=0.02 * sx)
            else:
                G.stick_sendi('kaki_stick', pangkal, pivot, 0.02, -0.545,
                              0.028, 0.025)
            diganti += 1
    sisa_hook = sum(1 for o in bpy.data.objects if 'stick' in o.name
                    and any(m.type == 'HOOK' for m in o.modifiers))
    print(f"MIGRASI_STICK_POLOS diganti={diganti} hook_tersisa={sisa_hook}",
          flush=True)
_migrasi_stick_polos()
# 3) helper/armature tidak boleh ikut render
for o in bpy.data.objects:
    if o.type == 'ARMATURE':
        o.hide_render = True
    # garis jahitan celana tipis terang di betis terbaca rangka putih
    if o.name.split('.')[0].startswith('celana_jahitan'):
        o.hide_render = True

# ---------- cahaya pagi/magrib/malam, langit bergradasi ----------
w = scene.world or bpy.data.worlds.new("World")
scene.world = w; w.use_nodes = True
w.node_tree.nodes.clear()
_tc = w.node_tree.nodes.new('ShaderNodeTexCoord')
_sep = w.node_tree.nodes.new('ShaderNodeSeparateXYZ')
_ramp = w.node_tree.nodes.new('ShaderNodeValToRGB')
_ramp.color_ramp.elements[0].position = 0.42
_ramp.color_ramp.elements[1].position = 0.72
_bg = w.node_tree.nodes.new('ShaderNodeBackground')
_out = w.node_tree.nodes.new('ShaderNodeOutputWorld')
w.node_tree.links.new(_tc.outputs["Normal"], _sep.inputs[0])
w.node_tree.links.new(_sep.outputs["Z"], _ramp.inputs[0])
# awan noise bergerak pelan di atas horizon (standar referensi:
# langit bergradasi + berawan, bukan rata)
_map_awan = w.node_tree.nodes.new('ShaderNodeMapping')
_map_awan.inputs['Scale'].default_value = (2.2, 2.2, 5.0)
w.node_tree.links.new(_tc.outputs["Normal"], _map_awan.inputs[0])
_noise_awan = w.node_tree.nodes.new('ShaderNodeTexNoise')
_noise_awan.inputs['Scale'].default_value = 1.15
_noise_awan.inputs['Detail'].default_value = 4.0
_noise_awan.inputs['Roughness'].default_value = 0.75
w.node_tree.links.new(_map_awan.outputs[0], _noise_awan.inputs[0])
_cramp_awan = w.node_tree.nodes.new('ShaderNodeValToRGB')
_cramp_awan.color_ramp.elements[0].position = 0.52
_cramp_awan.color_ramp.elements[0].color = (0, 0, 0, 1)
_cramp_awan.color_ramp.elements[1].position = 0.74
_cramp_awan.color_ramp.elements[1].color = (1, 1, 1, 1)
w.node_tree.links.new(_noise_awan.outputs['Fac'], _cramp_awan.inputs[0])
_cloudmix = w.node_tree.nodes.new('ShaderNodeMixRGB')
_cloudmix.inputs[2].default_value = (1.0, 0.88, 0.78, 1)
w.node_tree.links.new(_ramp.outputs[0], _cloudmix.inputs[1])
_cfac = w.node_tree.nodes.new('ShaderNodeMath')
_cfac.operation = 'MULTIPLY'; _cfac.inputs[1].default_value = 0.45
w.node_tree.links.new(_cramp_awan.outputs[0], _cfac.inputs[0])
w.node_tree.links.new(_cfac.outputs[0], _cloudmix.inputs[0])
w.node_tree.links.new(_cloudmix.outputs[0], _bg.inputs[0])
w.node_tree.links.new(_bg.outputs[0], _out.inputs[0])
SUN = None
for o in bpy.data.objects:
    if o.type == 'LIGHT' and o.data.type == 'SUN':
        SUN = o
    if o.name.startswith(("DS_", "WL_", "PJ_", "pj_", "HE_", "HE2_",
                          "HE3_", "RM_", "bebek_", "SL_")) \
            and not o.name.startswith("HE4_"):
        o.hide_render = True
    if o.name.split('.')[0] == "gigi" or "blush" in o.name.lower():
        o.hide_render = True

def cahaya(nama, loc, energi, warna=(1.0, 0.72, 0.42)):
    ld = bpy.data.lights.new(nama, 'POINT')
    ld.energy = energi; ld.color = warna; ld.shadow_soft_size = 0.3
    o = bpy.data.objects.new(nama, ld); o.location = loc
    scene.collection.objects.link(o); return o
LAMPU_ADEGAN = cahaya("HE4_lampu_adegan", (-12, 6, 3), 45)
LAMPU_BELAKANG = cahaya("HE4_lampu_belakang", (-12, 13.5, 2.4), 0)
LAMPU_SENTER = cahaya("HE4_lampu_senter", (-14.5, 10.3, 0.9), 0,
                      (1.0, 0.85, 0.55))

def set_cahaya(jenis_cahaya, gelap=0.0, siluet=0.0, senter=0.0):
    if jenis_cahaya == "magrib":
        _ramp.color_ramp.elements[0].color = (0.98, 0.48, 0.20, 1)
        _ramp.color_ramp.elements[1].color = (0.10, 0.16, 0.42, 1)
        _bg.inputs[1].default_value = 1.15
        if SUN:
            SUN.data.energy = 2.0; SUN.data.color = (1.0, 0.58, 0.30)
            SUN.rotation_euler = Vector((-0.9, -0.25, -0.28)).normalized(
                ).to_track_quat("-Z", "Y").to_euler()
        LAMPU_ADEGAN.data.energy = 115
    elif jenis_cahaya == "pagi":
        _ramp.color_ramp.elements[0].color = (0.95, 0.82, 0.58, 1)
        _ramp.color_ramp.elements[1].color = (0.30, 0.55, 1.0, 1)
        _bg.inputs[1].default_value = 0.9
        if SUN:
            SUN.data.energy = 2.9; SUN.data.color = (1.0, 0.88, 0.66)
            SUN.rotation_euler = Vector((-0.55, 0.3, -0.8)).normalized(
                ).to_track_quat("-Z", "Y").to_euler()
        LAMPU_ADEGAN.data.energy = 115
    else:  # malam horor tapi aset/karakter jelas, cahaya ke wajah
        _ramp.color_ramp.elements[0].color = (0.16, 0.13, 0.20, 1)
        _ramp.color_ramp.elements[1].color = (0.012, 0.030, 0.105, 1)
        _bg.inputs[1].default_value = 1.5 * (1 - 0.55 * gelap)
        if SUN:
            SUN.data.energy = 1.25 * (1 - 0.5 * gelap)
            SUN.data.color = (0.55, 0.68, 1.0)
            SUN.data.angle = math.radians(4)
            SUN.rotation_euler = Vector((0.6, -0.3, -0.7)).normalized(
                ).to_track_quat("-Z", "Y").to_euler()
        # siluet: cahaya depan turun drastis, lampu belakang naik
        LAMPU_ADEGAN.data.energy = (100 * (1 - 0.85 * siluet)
                                    * (1 - 0.45 * gelap))
    if jenis_cahaya == "magrib":
        _cloudmix.inputs[2].default_value = (1.0, 0.62, 0.38, 1)
        _cfac.inputs[1].default_value = 0.55
    elif jenis_cahaya == "pagi":
        _cloudmix.inputs[2].default_value = (1.0, 0.97, 0.92, 1)
        _cfac.inputs[1].default_value = 0.42
    else:
        _cloudmix.inputs[2].default_value = (0.32, 0.36, 0.52, 1)
        _cfac.inputs[1].default_value = 0.30
    LAMPU_BELAKANG.data.energy = 150 * siluet * (1 - 0.4 * gelap)
    LAMPU_SENTER.data.energy = 26 * senter

cam = bpy.data.objects.get("Kamera_AM") or bpy.data.objects.new(
    "Kamera_AM", bpy.data.cameras.new("Kamera_AM"))
if cam.name not in scene.collection.objects:
    scene.collection.objects.link(cam)
scene.camera = cam
cam.data.clip_end = 300

def _ss(x):
    x = max(0.0, min(1.0, x)); return x * x * (3 - 2 * x)
def _smoother(x):
    x = max(0.0, min(1.0, x)); return x * x * x * (x * (x * 6 - 15) + 10)

# ---------- aktor + cache rig ----------
AM = {o.name[3:]: o for o in bpy.data.objects
      if o.parent is None and o.name.startswith("AM_")}
ANAK_AM, WAJAH = {}, {}
for _n, _o in AM.items():
    ANAK_AM[_n] = [_o] + list(_o.children_recursive)
    WAJAH[_n] = {}
    for _c in _o.children_recursive:
        if _c.name.startswith("wajah_"):
            WAJAH[_n][_c.name.split('.')[0][6:]] = \
                [_c] + list(_c.children_recursive)
_WAJAH_SET = {id(o) for grup in WAJAH.values() for lst in grup.values()
              for o in lst}
ALIS = {}
for _n, _o in AM.items():
    ALIS[_n] = {}
    for _c in _o.children_recursive:
        if _c.name.startswith("wajah_"):
            ALIS[_n][_c.name.split('.')[0][6:]] = [
                (a, tuple(a.location), tuple(a.rotation_euler))
                for a in _c.children_recursive
                if a.name.split('.')[0] == "alis"]
# variasi alis bergerak >=6 (standar referensi, pola Rusli)
ALIS_VAR = {
    "biasa":   (0.000, 0, 0, 0),
    "tegas":   (-0.022, -20, 20, 0),
    "curiga":  (-0.010, -24, 8, 0.030),
    "kaget":   (0.038, 14, -14, 0),
    "haru":    (0.026, 22, -22, 0),
    "sedih":   (-0.014, 18, -18, 0),
    "tertawa": (0.020, 10, -10, 0),
    "heran":   (0.012, -6, -4, 0.036),
}
ALIS_DIPAKAI = set()
def _fase_nama(nama):
    return (sum(ord(c) * (i + 3) for i, c in enumerate(nama)) % 97) / 97.0
def terapkan_alis(r, brow, tg):
    ALIS_DIPAKAI.add(brow)
    dz, ml, mr, satu = ALIS_VAR.get(brow, ALIS_VAR["biasa"])
    goyang = 0.007 * math.sin(tg * 2.3 + _fase_nama(r.name) * 6.28)
    for expr, daftar in ALIS[r.name[3:]].items():
        for a, loc0, rot0 in daftar:
            kiri = loc0[0] < 0
            a.location = (loc0[0], loc0[1],
                          loc0[2] + dz + goyang + (satu if kiri else 0))
            a.rotation_euler = (rot0[0], rot0[1],
                                rot0[2] + math.radians(
                                    (ml if kiri else mr)
                                    + 3.0 * math.sin(
                                        tg * 1.9 + _fase_nama(r.name) * 9)))
GIGI_BLUSH = [o for o in bpy.data.objects
              if o.name.split('.')[0] == "gigi"
              or "blush" in o.name.lower()]

def _sembunyi(o, val):
    if o.hide_render != val:
        o.hide_render = val
    if o.hide_viewport != val:
        o.hide_viewport = val
def tampil(root_obj, on=True):
    for o in ANAK_AM[root_obj.name[3:]]:
        if o.name.split('.')[0].startswith('celana_jahitan'):
            _sembunyi(o, True); continue
        if id(o) in _WAJAH_SET:
            if not on:
                _sembunyi(o, True)
            continue
        _sembunyi(o, not on)
def hanya(cast):
    for n, r in AM.items():
        tampil(r, n in cast)
def tampil_root(root, on):
    if not root:
        return
    for x in [root] + list(root.children_recursive):
        if x.name.startswith("wajah_"):
            if not on:
                _sembunyi(x, True)
            continue
        _sembunyi(x, not on)

# ---------- 41 shot, 16 chunk VO ----------
# (nama, jenis, cast, cam, target, lens, gerak_cam, cahaya, bobot)
SHOTS = []
def shot(nama, jenis, cast, loc, target, lens, gc, cahaya_, bobot):
    SHOTS.append((nama, jenis, set(cast), loc, target, lens, gc,
                  cahaya_, bobot))
D, BI, SI, N1, N2, SA, AG = ("darto", "anak_bima", "anak_sinta",
                         "anak_ngaji1", "anak_ngaji2", "sari", "agus")
ANAK3 = {BI, N1, N2}
shot("01a_atas_desa_pagi_turun_pematang", "atas_sawah", {D},
     (-21.5, 2.5, 9.5), (-14.8, 11.2, 0.4), 34, "turun", "pagi", 2.7)
shot("01b_jejak_raksasa_pematang_cu", "jejak_cu", set(),
     (-13.55, 9.25, 1.75), (-14.70, 10.70, 0.15), 50, "dolly", "pagi", 2.7)
shot("01c_jejak_mengelilingi_sawah", "jejak_keliling", {D},
     (-10.9, 6.1, 2.6), (-14.6, 11.0, 0.45), 40, "pan", "pagi", 2.7)
shot("01d_jejak_hilang_tepi_saluran_cu", "jejak_hilang_cu", set(),
     (-11.0, 8.2, 1.10), (-12.35, 10.85, 0.20), 44, "dolly", "pagi", 2.7)
shot("02a_anak_mengaji_datang_pematang", "anak_jalan", ANAK3,
     (-12.35, 7.05, 1.6), (-15.85, 10.90, 0.80), 46, "pan", "pagi", 1.9)
shot("02b_anak_mundur_kaget_jejak", "anak_mundur", ANAK3,
     (-12.1, 6.7, 1.55), (-15.2, 10.55, 0.78), 44, "dolly", "pagi", 1.7)
shot("03a_bima_dialog_jejak_siapa_cu", "bima_dialog", {BI},
     (-13.55, 8.75, 1.08), (-14.95, 10.60, 0.72), 48, "dolly", "pagi", 1.9)
shot("04a_warga_tunjuk_sawah_takut", "warga_tunjuk", ANAK3,
     (-11.6, 6.4, 1.75), (-15.2, 10.65, 0.80), 42, "pan", "pagi", 2.6)
shot("04b_pocong_sekilas_rumpun_padi", "pocong_sekilas", {BI, N1},
     (-12.6, 6.8, 1.8), (-16.0, 11.35, 0.90), 42, "pan", "pagi", 2.6)
shot("05a_pematang_sepi_tidak_ada_anak", "pematang_sepi", set(),
     (-11.4, 7.3, 2.2), (-15.0, 11.0, 0.40), 42, "pan", "pagi", 2.3)
shot("05b_darto_santai_teras_rumah", "darto_santai_teras", {D, SA},
     (-0.1, 4.5, 1.85), (4.7, 8.45, 0.85), 42, "dolly", "pagi", 2.3)
shot("05c_darto_santai_menatap_sawah", "darto_santai_sawah", {D},
     (1.2, 5.3, 1.7), (4.55, 8.35, 0.90), 46, "dolly", "pagi", 2.3)
shot("06a_darto_magrib_berangkat_sawah", "darto_magrib_jalan", {D},
     (-11.3, 7.3, 1.35), (-14.85, 10.95, 0.85), 42, "pan", "magrib", 2.5)
shot("06b_ember_senter_kecil_cu", "ember_senter_cu", {D},
     (-12.35, 8.55, 1.20), (-14.60, 10.80, 0.78), 46, "dolly", "magrib", 2.1)
shot("07a_rumpun_padi_malam_pluk", "rumpun_pluk", set(),
     (-13.2, 8.3, 1.0), (-15.6, 11.3, 0.70), 46, "dolly", "malam", 3.4)
shot("07b_lumpur_berdecak_air_bergerak_cu", "lumpur_sandal_cu", {D},
     (-13.25, 9.35, 1.05), (-14.65, 10.80, 0.28), 48, "dolly", "malam", 3.4)
shot("07c_bayangan_besar_melangkah_pematang", "bayangan_siluet", {D},
     (-13.55, 8.55, 0.85), (-16.15, 11.32, 0.92), 48, "pan", "malam", 3.7)
shot("08a_reveal_darto_senter_ember", "darto_reveal_wajah", {D},
     (-13.2, 8.9, 1.5), (-15.3, 11.0, 1.00), 46, "dolly", "malam", 2.7)
shot("08b_sandal_papan_lebar_cu", "reveal_sandal", {D},
     (-13.45, 8.95, 1.45), (-15.30, 10.92, 0.58), 42, "dolly", "malam", 2.7)
shot("09a_darto_dialog_tidak_tenggelam_cu", "darto_dialog", {D},
     (-13.65, 8.85, 1.50), (-15.3, 10.95, 0.95), 46, "dolly", "malam", 2.5)
shot("10a_darto_melangkah_lumpur_tidak_tenggelam", "sandal_lumpur_cu", {D},
     (-11.85, 9.95, 1.45), (-14.70, 10.78, 0.62), 44, "dolly", "malam", 2.2)
shot("10b_darto_periksa_belut_senter_cu", "periksa_belut", {D},
     (-13.35, 8.35, 1.35), (-14.90, 10.32, 0.55), 44, "dolly", "malam", 2.2)
shot("10c_belut_ember_bergerak_cu", "ember_jaga_cu", {D},
     (-12.15, 9.35, 0.80), (-13.75, 10.50, 0.45), 48, "dolly", "malam", 2.2)
shot("11a_langkah_padatkan_pematang_retak_cu", "padatkan_cu", {D},
     (-12.65, 8.90, 1.45), (-14.80, 10.88, 0.52), 44, "dolly", "malam", 2.6)
shot("11b_jejak_raksasa_dibiarkan_pematang", "jejak_ditinggalkan", {D},
     (-10.95, 7.05, 2.4), (-14.55, 11.0, 0.50), 42, "pan", "malam", 2.6)
shot("11c_pencuri_belut_mundur_takut", "pencuri_mundur", {AG},
     (-11.7, 6.6, 1.7), (-14.9, 10.7, 0.85), 42, "pan", "malam", 2.6)
shot("12a_belut_bukan_untuk_dijual", "darto_bawa_ember_malam", {D},
     (-11.5, 7.1, 1.5), (-14.7, 10.9, 0.88), 42, "pan", "malam", 2.6)
shot("12b_anak_tetangga_sakit_teras", "anak_sakit", {SI, SA, D},
     (-0.3, 4.2, 1.9), (4.75, 8.5, 0.75), 40, "dolly", "magrib", 2.6)
shot("12c_mangkuk_kosong_tiga_hari_cu", "mangkuk_kosong_cu", {SI, SA},
     (2.30, 5.70, 1.40), (5.10, 8.40, 0.62), 44, "dolly", "magrib", 2.6)
shot("13a_belut_goreng_hangat_cu", "mangkuk_cu", {SI, SA},
     (2.20, 5.60, 1.45), (5.10, 8.40, 0.65), 44, "orbit", "magrib", 3.2)
shot("13b_anak_sakit_tersenyum_makan_lagi", "sinta_makan", {SI, SA, D},
     (-0.15, 4.35, 1.95), (4.70, 8.50, 0.82), 40, "dolly", "magrib", 3.2)
shot("14a_darto_ajari_buat_sandal_papan_kecil", "ajari_sandal", {D, BI, N1},
     (-11.9, 7.2, 1.7), (-14.6, 10.7, 0.75), 42, "dolly", "pagi", 2.7)
shot("14b_anak_pakai_sandal_papan_kecil_cu", "sandal_kecil_cu", {BI},
     (-13.35, 10.95, 1.05), (-15.25, 10.45, 0.35), 48, "dolly", "pagi", 2.5)
shot("14c_anak_tertawa_melangkah_lumpur", "anak_sandal_jalan", ANAK3,
     (-12.75, 7.35, 1.60), (-15.35, 10.70, 0.80), 46, "pan", "pagi", 2.8)
shot("15a_jejak_kecil_ikuti_jejak_raksasa_cu", "jejak_kecil_cu", set(),
     (-13.15, 9.55, 2.25), (-15.40, 10.60, 0.10), 48, "pan", "pagi", 2.5)
shot("15b_anak_berani_berangkat_mengaji", "anak_berangkat", ANAK3,
     (-11.2, 7.4, 1.75), (-14.2, 10.75, 0.80), 42, "pan", "pagi", 2.7)
shot("15c_sawah_hidup_anak_lewat_pematang", "sawah_hidup", ANAK3 | {D},
     (-10.55, 6.45, 2.3), (-14.35, 10.85, 0.80), 42, "pan", "pagi", 2.7)
shot("16a_malam_jumat_jejak_lain_pematang", "jumat_jejak", {D},
     (-10.75, 7.15, 2.2), (-14.15, 11.05, 0.55), 42, "pan", "malam", 2.7)
shot("16b_jejak_basah_manusia_biasa_cu", "jejak_basah_cu", set(),
     (-11.35, 10.15, 0.85), (-11.75, 12.55, 0.18), 48, "dolly", "malam", 2.7)
shot("16c_jejak_basah_ke_pintu_air", "jejak_basah_pintu", set(),
     (-13.6, 9.9, 1.25), (-10.9, 13.6, 0.55), 44, "pan", "malam", 2.6)
shot("16d_darto_bima_heran_pintu_air_gelap", "heran_pintu", {D, BI},
     (-15.35, 7.55, 1.65), (-12.85, 11.25, 0.85), 42, "mundur", "malam", 2.8)

def _bobot_final():
    tj = os.path.join(BASE, "timeline.json")
    if not os.path.exists(tj):
        return {}
    data = json.load(open(tj))
    bobot = data.get("bobot_detik", {})
    cocok = sum(1 for x in SHOTS if x[0] in bobot)
    if cocok >= len(SHOTS) // 2:
        return bobot
    # nama shot Bagian A beda: pakai urutan bobot bila jumlah sama
    urutan = [s.get("nama") or s.get("shot") or s.get("id")
              for s in data.get("shots", [])]
    if len(urutan) == len(SHOTS) and all(n in bobot for n in urutan):
        return {SHOTS[i][0]: bobot[urutan[i]] for i in range(len(SHOTS))}
    if len(bobot) == len(SHOTS):
        vals = list(bobot.values())
        return {SHOTS[i][0]: vals[i] for i in range(len(SHOTS))}
    return {}
# ritme referensi: reaksi cepat ~1,3 dtk, penjelasan sampai ~6 dtk.
# Faktor per shot dinormalisasi per chunk: total chunk = timeline
# audio persis (sinkron narasi), distribusi dalam chunk bervariasi.
RITME = {
    "01a_atas_desa_pagi_turun_pematang": 0.85,
    "01b_jejak_raksasa_pematang_cu": 1.35,
    "01c_jejak_mengelilingi_sawah": 1.05,
    "01d_jejak_hilang_tepi_saluran_cu": 0.75,
    "02a_anak_mengaji_datang_pematang": 1.45,
    "02b_anak_mundur_kaget_jejak": 0.55,
    "04a_warga_tunjuk_sawah_takut": 1.15,
    "04b_pocong_sekilas_rumpun_padi": 0.85,
    "05a_pematang_sepi_tidak_ada_anak": 0.80,
    "05b_darto_santai_teras_rumah": 1.10,
    "05c_darto_santai_menatap_sawah": 1.10,
    "06a_darto_magrib_berangkat_sawah": 1.30,
    "06b_ember_senter_kecil_cu": 0.70,
    "07a_rumpun_padi_malam_pluk": 0.85,
    "07b_lumpur_berdecak_air_bergerak_cu": 0.85,
    "07c_bayangan_besar_melangkah_pematang": 1.45,
    "08a_reveal_darto_senter_ember": 1.25,
    "08b_sandal_papan_lebar_cu": 0.75,
    "10a_darto_melangkah_lumpur_tidak_tenggelam": 1.20,
    "10b_darto_periksa_belut_senter_cu": 1.05,
    "10c_belut_ember_bergerak_cu": 0.75,
    "11a_langkah_padatkan_pematang_retak_cu": 1.10,
    "11b_jejak_raksasa_dibiarkan_pematang": 0.85,
    "11c_pencuri_belut_mundur_takut": 1.05,
    "12a_belut_bukan_untuk_dijual": 1.05,
    "12b_anak_tetangga_sakit_teras": 1.10,
    "12c_mangkuk_kosong_tiga_hari_cu": 0.85,
    "13a_belut_goreng_hangat_cu": 0.85,
    "13b_anak_sakit_tersenyum_makan_lagi": 1.15,
    "14a_darto_ajari_buat_sandal_papan_kecil": 1.15,
    "14b_anak_pakai_sandal_papan_kecil_cu": 0.70,
    "14c_anak_tertawa_melangkah_lumpur": 1.15,
    "15a_jejak_kecil_ikuti_jejak_raksasa_cu": 0.75,
    "15b_anak_berani_berangkat_mengaji": 1.10,
    "15c_sawah_hidup_anak_lewat_pematang": 1.15,
    "16a_malam_jumat_jejak_lain_pematang": 0.90,
    "16b_jejak_basah_manusia_biasa_cu": 1.20,
    "16c_jejak_basah_ke_pintu_air": 1.05,
    "16d_darto_bima_heran_pintu_air_gelap": 0.85,
}
GRUP_CHUNK = [4, 2, 1, 2, 3, 2, 3, 2, 1, 3, 3, 3, 2, 3, 3, 4]
def _bobot_ritme(bobot):
    dasar = [bobot.get(x[0], x[8]) for x in SHOTS]
    hasil, i = {}, 0
    for g in GRUP_CHUNK:
        grup = SHOTS[i:i + g]; tot = sum(dasar[i:i + g])
        fak = [RITME.get(x[0], 1.0) * dasar[i + j]
               for j, x in enumerate(grup)]
        skala = tot / max(0.01, sum(fak))
        for j, x in enumerate(grup):
            hasil[x[0]] = fak[j] * skala
        i += g
    return hasil
def timeline():
    bobot = _bobot_ritme(_bobot_final())
    ns = [max(24, int(round(bobot.get(x[0], x[8]) * FPS)))
          for x in SHOTS]
    # total persis timeline audio final (2623 frame): selisih
    # pembulatan ritme dipotong/ditambah di shot terpanjang
    tj = os.path.join(BASE, "timeline.json")
    if os.path.exists(tj):
        total_target = json.load(open(tj)).get("total_frame")
        if total_target:
            diff = sum(ns) - int(total_target)
            i_max = ns.index(max(ns))
            ns[i_max] -= diff
    hasil, f = [], 1
    for (nama, jenis, cast, loc, target, lens, gc, cah, b), n in \
            zip(SHOTS, ns):
        hasil.append((nama, jenis, cast, loc, target, lens, gc, cah,
                      f, f + n - 1))
        f += n
    return hasil
TL = {x[0]: (x[8], x[9]) for x in timeline()}
TOTAL_FRAME = timeline()[-1][9]
TOTAL_DETIK = TOTAL_FRAME / FPS
def T(nama, frac=0.0):
    s0, s1 = TL[nama]
    return (s0 + frac * (s1 - s0 + 1)) / FPS

# Lip-sync dialog envelope VO asli Bagian A (digit 0-9/frame
# @24fps; diganti envelope asli sesudah timeline/audio final).
# Bima chunk03, Darto chunk09. Narasi Bodi amp=0 mulut tertutup;
# tertawa tidak ditimpa.
LIPSYNC = {
    # envelope asli qa/envelope_lipsync_data.py (audio final 22 Des)
    "anak_bima": [(15.608, "86300000000000013431357666443565333300")],
    "darto": [(53.652, "125763466300258876653211001455320000233246852135553122433454310000")],
}
def amp_lipsync(nama, tg):
    for mulai, digit in LIPSYNC.get(nama, ()):
        i = int((tg - mulai) * FPS)
        if 0 <= i < len(digit):
            return int(digit[i]) / 9.0
    return 0.0

# ---------- posisi + gerak kontinu per jenis ----------
# POS: jenis -> aktor -> (x, y, hadap, z) 0=selatan, 90=timur,
# -90=barat, 180=utara. MOVE: aktor -> (p0, p1, h0, h1, u0, u1,
# mode, durasi_shot). Jalan: kecepatan ~0,55 m/dtk = cadence
# 1 langkah/dtk x stride 0,55 m; fase kaki dari jarak tempuh.
POS = {
    "anak_mundur": {BI: (-15.55, 10.85, 38, 0.16),
                    N1: (-14.65, 11.20, 22, 0.16),
                    N2: (-16.45, 10.45, 46, 0.16)},
    "bima_dialog": {BI: (-15.30, 10.70, 38, 0.16)},
    "pocong_sekilas": {BI: (-15.05, 10.55, 34, 0.16),
                       N1: (-14.15, 10.95, 42, 0.16)},
    "warga_tunjuk": {BI: (-15.30, 10.70, 36, 0.16),
                     N1: (-14.40, 11.05, 44, 0.16),
                     N2: (-16.20, 10.35, 28, 0.16)},
    "darto_santai_teras": {D: (4.35, 8.35, -58, 0.05),
                           SA: (5.95, 8.30, -72, 0.05)},
    "darto_santai_sawah": {D: (4.35, 8.35, -78, 0.05)},
    "ember_senter_cu": {D: (-14.85, 10.80, 48, 0.20)},
    "lumpur_sandal_cu": {D: (-14.70, 10.85, 52, 0.20)},
    "reveal_sandal": {D: (-15.35, 10.95, 42, 0.20)},
    "darto_reveal_wajah": {D: (-15.35, 10.95, 42, 0.20)},
    "darto_dialog": {D: (-15.35, 10.95, 42, 0.20)},
    "periksa_belut": {D: (-15.05, 10.70, 38, 0.16)},
    "jejak_ditinggalkan": {D: (-13.55, 10.60, 48, 0.20)},
    "ember_jaga_cu": {D: (-14.35, 10.55, 42, 0.20)},
    "anak_sakit": {SI: (4.85, 8.55, -55, 0.14),
                   SA: (5.95, 8.30, -72, 0.05),
                   D: (3.85, 9.20, -38, 0.05)},
    "mangkuk_cu": {SI: (4.85, 8.55, -55, 0.14),
                   SA: (5.95, 8.30, -72, 0.05)},
    "sinta_makan": {SI: (4.85, 8.55, -55, 0.14),
                    SA: (5.95, 8.30, -72, 0.05),
                    D: (3.85, 9.20, -38, 0.05)},
    "sari_darto_senyum": {SI: (4.85, 8.55, -55, 0.14),
                          SA: (5.95, 8.30, -72, 0.05),
                          D: (3.85, 9.20, -38, 0.05)},
    "ajari_sandal": {D: (-13.85, 11.15, 48, 0.20),
                     BI: (-15.35, 10.45, 34, 0.20),
                     N1: (-16.45, 10.40, 42, 0.20)},
    "sandal_kecil_cu": {BI: (-15.30, 10.50, 36, 0.20)},
    "jumat_jejak": {D: (-13.20, 10.75, 55, 0.16)},
    "heran_pintu": {D: (-12.75, 10.90, -32, 0.16),
                    BI: (-13.65, 10.45, -22, 0.16)},
    "sawah_hidup": {D: (-13.35, 11.35, 40, 0.20)},
    "mangkuk_kosong_cu": {SI: (4.85, 8.55, -55, 0.14),
                          SA: (5.95, 8.30, -72, 0.05)},
}
MOVE = {
    "atas_sawah": {D: ((-17.2, 11.45), (-15.55, 10.75), 62, 58,
                       0.0, 1.0, "jalan", 3.6)},
    "jejak_keliling": {D: ((-15.55, 10.75), (-13.85, 10.15), 58, 62,
                           0.0, 1.0, "jalan", 3.4)},
    "anak_jalan": {
        BI: ((-16.92, 11.52), (-15.55, 10.85), 58, 52, 0.0, 1.0,
             "jalan", 1.9),
        N1: ((-15.70, 11.70), (-14.65, 11.20), 58, 48, 0.0, 1.0,
             "jalan", 1.9),
        N2: ((-17.50, 10.95), (-16.45, 10.45), 58, 54, 0.0, 1.0,
             "jalan", 1.9)},
    "darto_magrib_jalan": {D: ((-16.56, 11.58), (-14.95, 10.85), 62, 55,
                               0.0, 1.0, "jalan", 2.5)},
    "bayangan_siluet": {D: ((-17.92, 12.08), (-15.35, 10.95), 64, 48,
                            0.0, 1.0, "jalan", 3.7)},
    "sandal_lumpur_cu": {D: ((-15.35, 11.10), (-14.15, 10.50), 60, 52,
                             0.0, 1.0, "jalan", 2.3)},
    "padatkan_cu": {D: ((-15.45, 11.20), (-14.15, 10.60), 60, 54,
                        0.0, 1.0, "jalan", 2.6)},
    "pencuri_mundur": {AG: ((-15.85, 11.20), (-14.45, 10.55), 62, 58,
                            0.0, 1.0, "jalan", 2.6)},
    "darto_bawa_ember_malam": {D: ((-16.15, 11.40), (-14.75, 10.80),
                                   62, 54, 0.0, 1.0, "jalan", 2.6)},
    "anak_sandal_jalan": {
        BI: ((-16.35, 11.15), (-14.90, 10.45), 58, 50, 0.0, 1.0,
             "jalan", 2.8),
        N1: ((-17.45, 11.45), (-16.05, 10.80), 58, 52, 0.0, 1.0,
             "jalan", 2.8),
        N2: ((-15.35, 10.85), (-13.95, 10.20), 58, 54, 0.0, 1.0,
             "jalan", 2.8)},
    "anak_berangkat": {
        BI: ((-15.90, 11.35), (-14.45, 10.70), 62, 56, 0.0, 1.0,
             "jalan", 2.7),
        N1: ((-17.00, 11.65), (-15.60, 11.00), 62, 54, 0.0, 1.0,
             "jalan", 2.7),
        N2: ((-14.90, 10.95), (-13.50, 10.35), 62, 58, 0.0, 1.0,
             "jalan", 2.7)},
    "sawah_hidup": {
        BI: ((-14.45, 10.70), (-13.05, 10.10), 56, 54, 0.0, 1.0,
             "jalan", 2.7),
        N1: ((-15.60, 11.00), (-14.25, 10.40), 54, 52, 0.0, 1.0,
             "jalan", 2.7),
        N2: ((-13.50, 10.35), (-12.15, 9.80), 58, 56, 0.0, 1.0,
             "jalan", 2.7)},
}
# jarak tempuh kumulatif sebelum shot jalan lanjutan (fase kaki
# kontinu antar-shot se-adegan, posisi tidak reset)
JARAK_AWAL = {("jejak_keliling", D): 1.79,
              ("sawah_hidup", BI): 1.58,
              ("anak_berangkat", BI): 0.27,
              ("anak_berangkat", N1): 0.55,
              ("anak_sandal_jalan", N1): 0.28,
              ("anak_sandal_jalan", N2): 0.55,
              ("anak_jalan", N1): 0.28, ("anak_jalan", N2): 0.55}
Z_JALAN = {}

def posisi_aktor(jenis, nama, u):
    """(x, y, hadap, z, kecepatan, jarak_tempuh, mode) frame ini."""
    mv = MOVE.get(jenis, {}).get(nama)
    if mv:
        p0, p1, h0, h1, u0, u1, mode, dur = mv
        k = max(0.0, min(1.0, (u - u0) / max(0.01, u1 - u0)))
        ke = _smoother(k) if mode == "geser" else k
        x = p0[0] + (p1[0] - p0[0]) * ke
        y = p0[1] + (p1[1] - p0[1]) * ke
        hadap = h0 + (h1 - h0) * _smoother(k)
        kec = math.dist(p0, p1) / max(0.1, (u1 - u0) * dur) \
            if u0 <= u <= u1 else 0.0
        jarak = JARAK_AWAL.get((jenis, nama), 0.0) \
            + math.dist(p0, p1) * ke
        return x, y, hadap, Z_JALAN.get(jenis, 0.20), kec, jarak, mode
    x, y, hadap, z = POS.get(jenis, {}).get(nama, (-14.5, 10.8, 42, 0.16))
    return x, y, hadap, z, 0.0, 0.0, "diam"

# ---------- pose halus per jenis ----------
def P(expr, lk=(-8, 12, 4), rk=(-8, -12, -4), kep=(2, 0, 4),
      brot=(0, 0, 0), bloc=(0, 0, 0.55)):
    return {"expr": expr, "lengan_kiri_rot": lk, "lengan_kanan_rot": rk,
            "kepala_rot": kep, "badan_rot": brot, "badan_loc": bloc}
KAGET1 = P("kaget", (-45, 65, 10), (-45, -65, -10), (-14, 0, -6), (7, 0, 0))
KAGET2 = P("kaget", (-52, 30, 12), (-95, -32, -12), (-10, 0, 10), (6, 0, 0))
SEQ = {
    "anak_mundur": {n: [(0.85, KAGET1), (0.85, KAGET2)]
                    for n in (BI, N1, N2)},
    "pocong_sekilas": {BI: [(1.3, KAGET1), (1.3, KAGET2)],
                       N1: [(1.3, KAGET2), (1.3, KAGET1)]},
    "darto_santai_teras": {D: [(1.65, P("senyum", (-24, 18, 8), (-58, -18, -12),
                                  (-4, 0, -7), (-5, 0, 0))),
                         (1.65, P("senyum", (-42, 22, 10), (-34, -20, -10),
                                  (2, 0, 7), (-4, 0, 0)))]},
    "ember_senter_cu": {D: [(1.0, P("senyum", (-30, 18, 8), (-72, -16, -12),
                                    (10, 0, -6), (-9, 0, 0),
                                    (0, 0.03, 0.51))),
                            (1.0, P("senyum", (-44, 20, 10), (-58, -18, -10),
                                    (6, 0, 6), (-7, 0, 0),
                                    (0, 0.02, 0.52)))]},
    "darto_reveal_wajah": {D: [(1.25, P("senyum", (-24, 18, 8),
                                        (-88, -14, -10), (2, 0, -7),
                                        (-6, 0, 0))),
                               (1.25, P("senyum", (-46, 24, 12),
                                        (-62, -18, -12), (5, 0, 7),
                                        (-5, 0, 0)))]},
    "ajari_sandal": {
        D: [(1.3, P("senyum", (-52, 16, 14), (-78, -12, -10),
                    (18, 0, 5), (-24, 0, 2), (0, 0.04, 0.48))),
            (1.3, P("senyum", (-36, 18, 10), (-92, -10, -8),
                    (10, 0, -5), (-14, 0, -2), (0, 0.03, 0.50)))],
        BI: [(1.3, P("senyum", (-30, 18, 8), (-64, -16, -12),
                     (12, 0, -6), (-10, 0, 0), (0, 0.03, 0.51))),
             (1.3, P("senyum", (-48, 20, 10), (-44, -18, -10),
                     (8, 0, 6), (-8, 0, 0), (0, 0.02, 0.52)))],
        N1: [(1.3, P("senyum", (-44, 20, 10), (-40, -18, -10),
                     (10, 0, 5), (-9, 0, 0), (0, 0.03, 0.51))),
             (1.3, P("senyum", (-28, 18, 8), (-70, -14, -12),
                     (14, 0, -5), (-12, 0, 0), (0, 0.04, 0.50)))]},
    "sandal_kecil_cu": {BI: [(1.2, P("senyum", (-34, 18, 10),
                                     (-66, -16, -12), (16, 0, -5),
                                     (-16, 0, 0), (0, 0.04, 0.49))),
                             (1.2, P("senyum", (-52, 20, 12),
                                     (-46, -18, -10), (12, 0, 6),
                                     (-12, 0, 0), (0, 0.03, 0.50)))]},
    "heran_pintu": {
        D: [(1.35, P("kaget", (-20, 18, 6), (-108, -10, -6),
                     (-8, 0, -8), (-6, 0, 0))),
            (1.35, P("kaget", (-52, 30, 12), (-95, -32, -12),
                     (-6, 0, 10), (6, 0, 0)))],
        BI: [(1.35, KAGET1), (1.35, KAGET2)]},
    "jumat_jejak": {D: [(1.25, P("kaget", (-30, 22, 8), (-88, -18, -10),
                                 (8, 0, -7), (-8, 0, 0),
                                 (0, 0.03, 0.51))),
                        (1.25, P("kaget", (-48, 28, 12), (-58, -24, -12),
                                 (12, 0, 6), (-10, 0, 0),
                                 (0, 0.02, 0.52)))]},
}
EXPR_JALAN = {"atas_sawah": "netral", "jejak_keliling": "netral",
              "anak_jalan": "senyum", "pencuri_mundur": "kaget",
              "darto_magrib_jalan": "senyum",
              "bayangan_siluet": "netral",
              "sandal_lumpur_cu": "senyum", "padatkan_cu": "senyum",
              "darto_bawa_ember_malam": "senyum",
              "anak_sandal_jalan": "tertawa",
              "anak_berangkat": "senyum", "sawah_hidup": "senyum"}
OFFSET = {D: 0.0, BI: 0.37, SI: 0.73, N1: 1.11, N2: 1.53, SA: 1.91, AG: 2.29}

def tertawa_tangan_atas(r, tg, nama):
    # perut bergoyang + kepala goyang (gerak_tertawa) + KEDUA
    # tangan menjulang ke atas terlihat (lengan +-140 derajat,
    # koreksi pengguna 21 Des 13:31), mulut berlubang + lidah
    G.gerak_tertawa(r, tg + OFFSET[nama])
    d = G._parts(r)
    g = math.sin((tg + OFFSET[nama]) * 2 * math.pi * 2.6)
    if nama in (N2, SA, SI):  # hijab: atas-depan, bebas jilbab dada
        d["lengan_kiri"].rotation_euler = (
            math.radians(-122 + 9 * g), math.radians(84),
            math.radians(14))
        d["lengan_kanan"].rotation_euler = (
            math.radians(-122 - 9 * g), math.radians(-84),
            math.radians(-14))
    else:
        d["lengan_kiri"].rotation_euler = (
            math.radians(-70 + 9 * g), math.radians(125),
            math.radians(20))
        d["lengan_kanan"].rotation_euler = (
            math.radians(-70 - 9 * g), math.radians(-125),
            math.radians(-20))
    for k in ("siku_kiri", "siku_kanan"):
        if k in d:
            d[k].rotation_euler = (math.radians(-6 + 6 * g), 0, 0)

def pose_aktor(jenis, nama, t, tg, u, kec, jarak, mode):
    r = AM[nama]
    if jenis == "sawah_hidup" and nama == D:
        tertawa_tangan_atas(r, tg, nama)
        return
    if jenis == "darto_dialog" and u > 0.72:
        tertawa_tangan_atas(r, tg, nama)  # dialog sambil tertawa
        return
    if jenis in ("bima_dialog", "darto_dialog"):
        # gestur bicara; mulut dari envelope di siapkan()
        G.gerak_bicara(r, tg, semangat=0.9, amp=0.0)
        if jenis == "bima_dialog":  # wajah kaget-penasaran, mulut kecil
            G.set_expr(r, "kaget")
            d = G._parts(r)  # gestur spesifik: menunjuk jejak di bawah
            tunjuk = 0.5 + 0.5 * math.sin(tg * 2 * math.pi * 0.9)
            d["lengan_kanan"].rotation_euler = (
                math.radians(-58 - 22 * tunjuk), math.radians(-14), 0)
            d["kepala"].rotation_euler = (
                math.radians(14 - 10 * tunjuk), 0,
                math.radians(-6 * tunjuk))  # kepala memimpin gestur
        return
    if jenis == "periksa_belut":
        G.gerak_membungkuk(r, tg, dalam=0.85, expr="senyum")
        d = G._parts(r)  # tangan kanan memegang senter ke belut
        d["lengan_kanan"].rotation_euler = (
            math.radians(-64), math.radians(-16), math.radians(-10))
        return
    if jenis in ("anak_sakit", "mangkuk_cu", "mangkuk_kosong_cu",
                 "sinta_makan", "darto_santai_teras",
                 "darto_santai_sawah"):
        if nama == SI:  # duduk di tikar, tangan kanan ke mangkuk
            G.gerak_diam_hidup(r, tg + OFFSET[nama], "senyum")
            d = G._parts(r)
            d["badan"].location = (0, 0, 0.34)
            angkat = 0.5 + 0.5 * math.sin(tg * 2 * math.pi * 0.45)
            d["lengan_kanan"].rotation_euler = (
                math.radians(-52 - 34 * angkat), math.radians(-20), 0)
            d["kepala"].rotation_euler = (
                math.radians(6 - 8 * angkat), 0,
                math.radians(4 * math.sin(tg * 0.8)))
            return
        if nama == D and jenis.startswith("darto_santai"):
            seq = SEQ.get("darto_santai_teras", {}).get(D)
            G.gerak_pose_halus(r, t, seq)
            return
        if nama == SA:  # Bu Sari wajah utuh, tersenyum, tangan gestur
            G.gerak_diam_hidup(r, tg + OFFSET[nama], "senyum")
            d = G._parts(r)
            d["lengan_kiri"].rotation_euler = (
                math.radians(-46 + 8 * math.sin(tg * 2.2)),
                math.radians(20), math.radians(8))
            return
        G.gerak_menunjuk(r, tg, "senyum")
        return
    if jenis in ("jejak_ditinggalkan", "warga_tunjuk"):
        G.gerak_menunjuk(r, tg, "kaget" if jenis == "warga_tunjuk"
                         else "senyum")
        return
    if mode == "jalan" and kec > 0.06:
        # melangkah nyata: fase dari jarak tempuh, 1 langkah =
        # 0,55 m; kaki bergantian terangkat-menapak, lutut
        # menekuk saat mengayun (gerak_jalan gaya_asalmula)
        G.gerak_jalan(r, jarak / 0.55,
                      expr=EXPR_JALAN.get(jenis, "senyum"), condong=7)
        d = G._parts(r)
        if jenis == "anak_sandal_jalan":  # tertawa: tangan atas
            g = math.sin((tg + OFFSET[nama]) * 2 * math.pi * 2.6)
            if nama in (N2, SA, SI):  # hijab atas-depan
                d["lengan_kiri"].rotation_euler = (
                    math.radians(-122 + 9 * g), math.radians(84),
                    math.radians(14))
                d["lengan_kanan"].rotation_euler = (
                    math.radians(-122 - 9 * g), math.radians(-84),
                    math.radians(-14))
            else:
                d["lengan_kiri"].rotation_euler = (
                    math.radians(-70 + 9 * g), math.radians(125),
                    math.radians(20))
                d["lengan_kanan"].rotation_euler = (
                    math.radians(-70 - 9 * g), math.radians(-125),
                    math.radians(-20))
            d["badan"].location.z += 0.02 * abs(g)  # perut goyang
            for k in ("siku_kiri", "siku_kanan"):
                if k in d:
                    d[k].rotation_euler = (math.radians(-4), 0, 0)
        # kepala memimpin gerak jalan (standar referensi)
        d["kepala"].rotation_euler.z += math.radians(
            5.0 * math.sin(jarak / 0.55 * math.pi - 0.7))
        if jenis in ("darto_magrib_jalan", "darto_bawa_ember_malam",
                     "bayangan_siluet"):
            # gestur spesifik mengangkat ember: lengan kanan
            # terangkat menahan beban, ember berayun di aset_update
            angkat = 0.5 + 0.5 * math.sin(jarak / 0.55 * math.pi)
            d["lengan_kanan"].rotation_euler = (
                math.radians(-40 - 14 * angkat), math.radians(-24),
                math.radians(-12))
            d["lengan_kiri"].rotation_euler = (
                math.radians(-48), math.radians(18), math.radians(10))
        return
    seq = SEQ.get(jenis, {}).get(nama)
    if seq:
        G.gerak_pose_halus(r, t + OFFSET.get(nama, 0), seq)
        d = G._parts(r)  # mikro-gerak jaminan tidak beku
        g = math.sin(tg * 2 * math.pi * 0.9 + OFFSET.get(nama, 0))
        d["kepala"].rotation_euler.z += math.radians(2.5 * g)
        d["lengan_kiri"].rotation_euler.x += math.radians(3.0 * g)
        d["lengan_kanan"].rotation_euler.x -= math.radians(3.0 * g)
        return
    G.gerak_diam_hidup(r, tg + OFFSET.get(nama, 0), "senyum")

# ---------- aset HE4 + hantu + elemen hidup ----------
def _obj(nama):
    return bpy.data.objects.get(nama)
JEJAK_R = _obj("HE4_jejak_raksasa")
JEJAK_K = _obj("HE4_jejak_kecil")
JEJAK_B = _obj("HE4_jejak_basah")
SANDAL_D = _obj("HE4_sandal_darto")
SANDAL_K = [_obj(f"HE4_sandal_kecil_{i}") for i in (1, 2, 3)]
EMBER = _obj("HE4_ember_belut")
BELUT_L = _obj("HE4_belut_lumpur")
PINTU = _obj("HE4_pintu_air")
MANGKUK = _obj("HE4_mangkuk_belut")
SENTER = _obj("HE4_senter")
TIKAR = _obj("HE4_tikar_sakit")
POCONG = _obj("HANTU_pocong"); KUNTI = _obj("HANTU_kuntilanak")
def _sebelah(root):
    return [c for c in root.children if "sebelah" in c.name] \
        if root else []
SEBELAH_D = _sebelah(SANDAL_D)
SEBELAH_K = [_sebelah(s) for s in SANDAL_K]
SEBELAH_AWAL = {}
for _s in SEBELAH_D + [x for lst in SEBELAH_K for x in lst]:
    SEBELAH_AWAL[_s.name] = tuple(_s.location)
BELUT_ANAK = [c for c in BELUT_L.children] if BELUT_L else []
BELUT_AWAL = [(c, tuple(c.location), tuple(c.rotation_euler))
              for c in BELUT_ANAK]
EMBER_BELUT = [c for c in EMBER.children
               if c.name.startswith("HE4_belut")] if EMBER else []
EMBER_BELUT_AWAL = [(c, tuple(c.location), tuple(c.rotation_euler))
                    for c in EMBER_BELUT]
PADI = []
for o in bpy.data.objects:
    if o.type == 'MESH' and o.name.split('.')[0] == "padi":
        q = o.matrix_world.translation
        if -26 <= q.x <= -12 and 2 <= q.y <= 18:
            PADI.append((o, tuple(o.rotation_euler)))
PADI = PADI[:70]
DAUN = []
for o in bpy.data.objects:
    if o.type == 'MESH' and ("pisang" in o.name.lower()
                             or "semak" in o.name.lower()
                             or "rumput" in o.name.lower()) \
            and not o.name.startswith(("DS_", "PJ_", "WL_", "RM_")):
        q = o.matrix_world.translation
        if -22 <= q.x <= 8 and 2 <= q.y <= 18:
            DAUN.append((o, tuple(o.rotation_euler)))
DAUN = DAUN[:50]
# uap mangkuk belut goreng (objek disebut bergerak) + roda pintu
UAP = []
_m_uap = bpy.data.materials.get("HE4_Uap") or bpy.data.materials.new("HE4_Uap")
_m_uap.use_nodes = True
_bs_uap = [n for n in _m_uap.node_tree.nodes
           if n.type == 'BSDF_PRINCIPLED'][0]
_bs_uap.inputs["Base Color"].default_value = (1, 0.97, 0.92, 1)
_bs_uap.inputs["Alpha"].default_value = 0.32
try:
    _m_uap.surface_render_method = 'DITHERED'
except Exception:
    pass
for _i in range(3):
    _o = G.sphere(f"HE4_uap_mangkuk_{_i}", None, (4.42, 7.98, 0.55),
                  (0.055, 0.055, 0.075), _m_uap, 12)
    _o.visible_shadow = False
    UAP.append(_o)
RODA_PINTU = [c for c in (PINTU.children_recursive if PINTU else [])
              if "roda" in c.name]
RIAK = _obj("riak_saluran")
RIAK_ANAK = [(c, tuple(c.location), tuple(c.scale))
             for c in RIAK.children_recursive] if RIAK else []
IKAN = _obj("ikan_kecil_saluran")
KUNANG = _obj("kunang_senja_sawah")
KUNANG_ANAK = [(c, tuple(c.location))
               for c in KUNANG.children_recursive] if KUNANG else []
AIR_SAWAH = [o for o in bpy.data.objects
             if o.name.split('.')[0] == "air_sawah"]
AIR_AWAL = [(o, tuple(o.location)) for o in AIR_SAWAH]

TERAS = {"darto_santai_teras", "darto_santai_sawah", "anak_sakit",
         "mangkuk_cu", "mangkuk_kosong_cu", "sinta_makan"}
SANDAL_D_ON = {"darto_magrib_jalan", "ember_senter_cu",
               "lumpur_sandal_cu", "bayangan_siluet",
               "reveal_sandal", "darto_reveal_wajah", "darto_dialog",
               "sandal_lumpur_cu", "periksa_belut", "padatkan_cu",
               "jejak_ditinggalkan", "ember_jaga_cu", "ajari_sandal",
               "darto_bawa_ember_malam", "sawah_hidup"}
EMBER_ON = {"darto_magrib_jalan", "ember_senter_cu",
            "bayangan_siluet", "reveal_sandal",
            "darto_reveal_wajah", "darto_dialog",
            "periksa_belut", "ember_jaga_cu",
            "darto_bawa_ember_malam"}
SENTER_ON = {"darto_magrib_jalan", "ember_senter_cu",
             "bayangan_siluet", "periksa_belut",
             "darto_reveal_wajah", "darto_bawa_ember_malam",
             "jumat_jejak"}
BELUT_ON = {"rumpun_pluk", "periksa_belut", "ember_jaga_cu",
            "lumpur_sandal_cu", "sandal_lumpur_cu"}
JEJAK_K_ON = {"ajari_sandal", "anak_sandal_jalan", "jejak_kecil_cu",
              "anak_berangkat", "sawah_hidup", "jumat_jejak"}
JEJAK_B_ON = {"jumat_jejak", "jejak_basah_cu", "jejak_basah_pintu",
              "heran_pintu", "pintu_air_gelap"}
SANDAL_K_ON = {"ajari_sandal": 3, "sandal_kecil_cu": 1,
               "anak_sandal_jalan": 3, "anak_berangkat": 3,
               "sawah_hidup": 3}
ANAK_SANDAL = [BI, N1, N2]

def _ikut_sandal(root, sebelah, x, y, hadap, z, jarak, jalan):
    """Sandal papan di kaki: root ikut aktor, sebelah papan
    terangkat-menapak bergantian mengikuti fase langkah
    (fase sama dengan gerak_jalan: f = jarak/0,55 * pi)."""
    if not root:
        return
    root.location = (x, y, z)
    root.rotation_euler = (0, 0, math.radians(hadap - 180))
    f = jarak / 0.55 * math.pi
    for i, s in enumerate(sebelah):
        loc0 = SEBELAH_AWAL[s.name]
        tanda = 1 if i == 0 else -1
        if jalan:
            ayun = math.sin(f) * tanda
            angkat = max(0.0, math.cos(f) * tanda)
            s.location = (loc0[0], loc0[1] + 0.15 * ayun,
                          loc0[2] + 0.055 * angkat)
            s.rotation_euler = (math.radians(9 * ayun), 0, 0)
        else:
            s.location = loc0
            s.rotation_euler = (0, 0, 0)

def aset_update(jenis, t, tg, u):
    teras = jenis in TERAS
    tampil_root(JEJAK_R, not teras)
    tampil_root(JEJAK_K, jenis in JEJAK_K_ON)
    tampil_root(JEJAK_B, jenis in JEJAK_B_ON)
    tampil_root(PINTU, not teras)
    tampil_root(BELUT_L, jenis in BELUT_ON)
    tampil_root(MANGKUK, jenis in ("anak_sakit", "mangkuk_cu",
                                   "mangkuk_kosong_cu", "sinta_makan"))
    tampil_root(TIKAR, jenis in ("anak_sakit", "mangkuk_cu",
                                 "mangkuk_kosong_cu", "sinta_makan"))
    if TIKAR:
        TIKAR.location = (4.85, 8.05, 0.07)
        TIKAR.rotation_euler = (0, 0, 0)
    if MANGKUK:  # rendah di depan Sinta, TIDAK menutupi Bu Sari
        MANGKUK.location = (4.42, 7.98, 0.30)
        MANGKUK.rotation_euler = (0, 0, math.radians(18))
    for i, o in enumerate(UAP):  # uap naik berputar dari mangkuk
        on = jenis in ("mangkuk_cu", "sinta_makan")
        _sembunyi(o, not on)
        if on:
            frac = (tg * 0.45 + i / 3.0) % 1.0
            o.location = (4.42 + 0.05 * math.sin(tg * 2.2 + i * 2.1),
                          7.98 + 0.03 * math.cos(tg * 1.8 + i),
                          0.52 + 0.38 * frac)
            sk = 0.7 + 0.9 * frac
            o.scale = (0.055 * sk, 0.055 * sk, 0.075 * sk)
    for o in RODA_PINTU:  # roda pintu air berputar pelan saat misteri
        if jenis in ("jejak_basah_pintu", "heran_pintu", "jumat_jejak"):
            o.rotation_euler.z = tg * 0.35
    # sandal Darto ikut kaki
    tampil_root(SANDAL_D, jenis in SANDAL_D_ON)
    if jenis in SANDAL_D_ON:
        x, y, hadap, z, kec, jarak, mode = posisi_aktor(jenis, D, u)
        _ikut_sandal(SANDAL_D, SEBELAH_D, x, y, hadap, 0.16, jarak,
                     mode == "jalan" and kec > 0.06)
    # sandal kecil anak ikut kaki masing-masing
    n_kecil = SANDAL_K_ON.get(jenis, 0)
    for i, s in enumerate(SANDAL_K):
        tampil_root(s, i < n_kecil)
        if i < n_kecil:
            nama = ANAK_SANDAL[i]
            x, y, hadap, z, kec, jarak, mode = posisi_aktor(
                jenis, nama, u)
            if jenis == "ajari_sandal" and i == 2:
                x, y, hadap, jarak, mode = -14.55, 10.15, 40, 0, "diam"
            _ikut_sandal(s, SEBELAH_K[i], x, y, hadap, 0.16, jarak,
                         mode == "jalan" and kec > 0.06)
    # ember belut: di tangan kanan saat jalan, di tanah saat diam
    tampil_root(EMBER, jenis in EMBER_ON)
    if jenis in EMBER_ON and EMBER:
        x, y, hadap, z, kec, jarak, mode = posisi_aktor(jenis, D, u)
        h = math.radians(hadap)
        kanan = (math.cos(h), math.sin(h))  # sisi kanan aktor
        if mode == "jalan" and kec > 0.06:
            bob = 0.035 * abs(math.sin(jarak / 0.55 * math.pi))
            EMBER.location = (x + kanan[0] * 0.58, y + kanan[1] * 0.58,
                              0.34 + bob)
        elif jenis in ("ember_jaga_cu", "reveal_sandal"):
            EMBER.location = (-13.55, 10.15, 0.10)
        else:
            EMBER.location = (x + kanan[0] * 0.72, y + kanan[1] * 0.72,
                              0.10 if not teras else 0.02)
        EMBER.rotation_euler = (0, 0, math.radians(hadap))
        # belut di ember mendongak-menggelepar
        for i, (c, loc0, rot0) in enumerate(EMBER_BELUT_AWAL):
            c.location = (loc0[0], loc0[1],
                          loc0[2] + 0.035 * abs(math.sin(
                              tg * 2.6 + i * 2.1)))
            c.rotation_euler = (rot0[0] + 0.16 * math.sin(
                                    tg * 3.1 + i * 1.7),
                                rot0[1],
                                rot0[2] + 0.22 * math.sin(
                                    tg * 2.3 + i * 2.4))
    # senter di tangan kiri Darto, cahaya ke arah belut/pematang
    tampil_root(SENTER, jenis in SENTER_ON)
    if jenis in SENTER_ON and SENTER:
        x, y, hadap, z, kec, jarak, mode = posisi_aktor(jenis, D, u)
        h = math.radians(hadap)
        depan = (math.sin(h), -math.cos(h))
        kiri = (-math.cos(h), -math.sin(h))
        if jenis == "periksa_belut":
            SENTER.location = (-14.72, 10.28, 0.62)
            SENTER.rotation_euler = (0, 0, math.radians(38 - 180))
            LAMPU_SENTER.location = (-14.85, 9.95, 0.55)
        else:
            bob = 0.03 * abs(math.sin(jarak / 0.55 * math.pi)) \
                if mode == "jalan" else 0.0
            SENTER.location = (x + depan[0] * 0.42 + kiri[0] * 0.30,
                               y + depan[1] * 0.42 + kiri[1] * 0.30,
                               0.92 + bob)
            SENTER.rotation_euler = (0, 0, math.radians(hadap - 180))
            LAMPU_SENTER.location = (
                SENTER.location.x + depan[0] * 0.9,
                SENTER.location.y + depan[1] * 0.9, 0.45)
    # belut lumpur menggelepar hidup: badan S berayun, kepala
    # mendongak, ekor menyapu; tidak menembus pematang (z tetap)
    for i, (c, loc0, rot0) in enumerate(BELUT_AWAL):
        c.location = (loc0[0] + 0.05 * math.sin(tg * 1.9 + i * 2.2),
                      loc0[1] + 0.04 * math.cos(tg * 1.6 + i * 1.8),
                      loc0[2] + 0.018 * abs(math.sin(tg * 3.4 + i)))
        c.rotation_euler = (rot0[0] + 0.10 * math.sin(tg * 3.0 + i * 2.0),
                            rot0[1] + 0.08 * math.sin(tg * 2.6 + i),
                            rot0[2] + 0.30 * math.sin(tg * 2.2 + i * 2.5))
    # pocong sekilas JELAS di rumpun padi: melompat maju,
    # tidak menutupi anak di depan
    if POCONG:
        if jenis == "pocong_sekilas":
            tampil_root(POCONG, True)
            k = u
            POCONG.location = (-16.95 + 0.75 * k, 12.25 - 0.18 * k, 0.05)
            POCONG.scale = (1.38, 1.38, 1.38)
            POCONG.rotation_euler = (0, 0, math.radians(48))
            G.gerak_pocong(POCONG, tg)
            LAMPU_BELAKANG.data.energy = 90  # pocong putih terbaca
            POCONG.location.z = 0.05 + POCONG.location.z
        else:
            tampil_root(POCONG, False)
    tampil_root(KUNTI, False)
    # elemen hidup: padi + daun pisang/semak bergoyang angin;
    # hanya bangunan diam
    angin = 1.45 if jenis in ("rumpun_pluk", "bayangan_siluet",
                              "jumat_jejak", "heran_pintu") else 1.0
    for i, (o, rot0) in enumerate(PADI):
        g = 0.020 * angin * math.sin(tg * 1.7 + i * 0.91)
        o.rotation_euler = (rot0[0] + g, rot0[1] + g * 0.6, rot0[2])
    for i, (o, rot0) in enumerate(DAUN):
        g = 0.016 * angin * math.sin(tg * 1.6 + i * 0.83)
        o.rotation_euler = (rot0[0] + g, rot0[1] + g * 0.6, rot0[2])
    # riak saluran tidak beraturan + ikan di bawah permukaan
    for i, (c, loc0, sk0) in enumerate(RIAK_ANAK):
        frac = (tg * (0.16 + 0.05 * (i % 3)) + i * 0.37) % 1.0
        s = 0.55 + 1.15 * frac
        c.scale = (sk0[0] * s, sk0[1] * s, sk0[2])
        c.location = (loc0[0] + 0.05 * math.sin(tg * 0.9 + i * 2.1),
                      loc0[1] + 0.10 * frac, loc0[2])
    if IKAN:
        IKAN.location = (-10.05 + 0.28 * math.sin(tg * 0.55),
                         10.5 + 1.15 * math.sin(tg * 0.34 + 0.8), 0.045)
        IKAN.rotation_euler = (0, 0, math.radians(
            90 + 55 * math.cos(tg * 0.34 + 0.8)))
    # permukaan air sawah beriak halus (tetap di bawah pematang)
    for i, (o, loc0) in enumerate(AIR_AWAL):
        o.location = (loc0[0], loc0[1],
                      loc0[2] + 0.004 * math.sin(tg * 2.1 + i * 1.3))
    # kunang-kunang malam/magrib melayang di atas sawah
    gelap = jenis not in ("atas_sawah", "jejak_cu", "jejak_keliling",
                          "anak_jalan", "anak_mundur", "bima_dialog",
                          "pocong_sekilas", "warga_tunjuk",
                          "pematang_sepi", "ajari_sandal",
                          "sandal_kecil_cu", "anak_sandal_jalan",
                          "jejak_kecil_cu", "anak_berangkat",
                          "sawah_hidup", "jejak_hilang_cu",
                          "darto_santai_teras", "darto_santai_sawah")
    for i, (c, loc0) in enumerate(KUNANG_ANAK):
        _sembunyi(c, not gelap)
        if gelap:
            c.location = (loc0[0] + 0.35 * math.sin(tg * 0.7 + i * 1.93),
                          loc0[1] + 0.35 * math.cos(tg * 0.53 + i * 2.41),
                          loc0[2] + 0.16 * math.sin(tg * 1.1 + i))
    for o in GIGI_BLUSH:  # TANPA GIGI, TANPA BLUSH selalu
        _sembunyi(o, True)

# ---------- kamera: gerak terbatas lalu berhenti, hard cut ----------
def kamera_anim(gc, u, loc, target, lens, jenis, tg, dur):
    loc, target = Vector(loc), Vector(target)
    e = _ss(u / 0.75)  # berhenti di 25% terakhir shot
    pos, tgt, ln = loc.copy(), target.copy(), lens
    if gc == "turun":  # atas sawah pagi turun ke pematang jejak
        pos = Vector((-24.0, -2.0, 13.0)).lerp(loc, e)
        tgt = Vector((-15.5, 8.0, 0.4)).lerp(target, e)
        ln = 30 + 4 * e
    elif gc == "mundur":  # mundur pelan, layar gelap bertahap
        pos = loc.lerp(Vector((-15.85, 7.15, 1.75)), _ss(u))
    elif gc == "orbit":
        ang = (e - 0.5) * math.radians(15)
        rel = loc - target
        ca, sa = math.cos(ang), math.sin(ang)
        pos = target + Vector((rel.x * ca - rel.y * sa,
                               rel.x * sa + rel.y * ca,
                               rel.z + 0.08 * e))
    elif gc == "pan":
        pos = loc + Vector((0.55 * e, -0.35 * e, 0.07 * e))
        tgt = target + Vector((0.30 * e, -0.22 * e, 0))
    else:  # dolly: objek disebut langsung CU, dorong pelan lalu stop
        arah = target - loc; arah.normalize()
        sisi = Vector((-arah.y, arah.x, 0))
        pos = (loc - arah * (0.55 * (1 - e)) + sisi * (0.22 * (1 - e))
               + Vector((0, 0, 0.10 * (1 - e))))
    getar = 0.0
    if jenis == "anak_mundur" and u * dur < 0.30:
        getar = 1 - (u * dur) / 0.30
    if getar > 0:
        pos = pos + Vector((math.sin(tg * 95) * 0.018 * getar, 0,
                            math.cos(tg * 83) * 0.011 * getar))
    # mikro-drift kamera selalu hidup: frame nyaris diam ~0%
    # (referensi 1,79%), framing tetap steady Bebek
    pos = pos + Vector((0.006 * math.sin(tg * 0.9),
                        0.004 * math.cos(tg * 0.7),
                        0.003 * math.sin(tg * 1.1)))
    cam.location = pos; cam.data.lens = ln
    cam.rotation_euler = (tgt - pos).to_track_quat('-Z', 'Y').to_euler()
    LAMPU_ADEGAN.location = (pos.x * 0.55 + tgt.x * 0.45,
                             pos.y * 0.55 + tgt.y * 0.45,
                             max(pos.z, tgt.z) + 1.7)
    LAMPU_BELAKANG.location = (tgt.x + 2.6, tgt.y + 2.8, 2.4)
    return pos

_KHUSUS = ("AM_", "HE4_", "HE_", "HE2_", "HE3_", "HANTU_", "bebek_",
           "beringin", "Kamera", "DS_", "WL_", "PJ_", "pj_",
           "RM_", "SL_", "rumah_04", "tanah", "jalan", "aspal",
           "air_saluran", "dasar_saluran", "pematang")
_CULL = []
for _o in bpy.data.objects:
    _anc, _khusus = _o, False
    while _anc:
        if _anc.name.startswith(_KHUSUS):
            _khusus = True; break
        _anc = _anc.parent
    if _khusus:
        if _o.name.startswith(("DS_", "WL_", "PJ_", "pj_", "RM_",
                               "SL_", "bebek_")) \
                or (_o.name.startswith(("HE_", "HE2_", "HE3_"))
                    and not _o.name.startswith("HE4_")) \
                or _o.name.split('.')[0] == "gigi" \
                or "blush" in _o.name.lower():
            _CULL.append((_o, None, True, True))
    elif _o.type == 'MESH':
        _tetap = ('gunung' in _o.name.lower()
                  or 'tanah' in _o.name.lower()
                  or 'sawah' in _o.name.lower())
        _CULL.append((_o, _o.matrix_world.translation.copy(),
                      _o.hide_render, _tetap))
def culling(target):
    tgt = Vector(target)
    for o, pos, hide_awal, tetap in _CULL:
        if pos is None:
            _sembunyi(o, True)
        elif tetap:
            _sembunyi(o, hide_awal)
        else:
            _sembunyi(o, hide_awal or (pos - tgt).length > 42)

def siapkan(f, tl, aktif=[None]):
    nama, jenis, cast, loc, target, lens, gc, cah, s0, s1 = next(
        x for x in tl if x[8] <= f <= x[9])
    if nama != aktif[0]:
        aktif[0] = nama; culling(target)
        print("SHOT", nama, s0, s1, flush=True)
    u = (f - s0) / max(1, (s1 - s0)); t = (f - s0) / FPS; tg = f / FPS
    gelap = _ss((u - 0.45) / 0.55) if jenis == "heran_pintu" else 0.0
    siluet = 1.0 if jenis == "bayangan_siluet" else 0.0
    senter = 1.0 if jenis in SENTER_ON else 0.0
    set_cahaya(cah, gelap, siluet, senter)
    hanya(cast)
    for nama_a in cast:
        if nama_a not in AM:
            continue
        x, y, hadap, z, kec, jarak, mode = posisi_aktor(jenis, nama_a, u)
        r = AM[nama_a]
        r.location = (x, y, z)
        r.rotation_euler = (0, 0, math.radians(hadap))
        pose_aktor(jenis, nama_a, t, tg, u, kec, jarak, mode)
    hanya(cast)
    _map_awan.inputs['Location'].default_value = (tg * 0.012, 0, 0)
    BROW_JENIS = {
        "anak_mundur": "kaget", "bima_dialog": "heran",
        "warga_tunjuk": "curiga", "pocong_sekilas": "kaget",
        "darto_santai_teras": "biasa", "darto_santai_sawah": "biasa",
        "bayangan_siluet": "tegas", "darto_reveal_wajah": "heran",
        "darto_dialog": "tertawa", "periksa_belut": "curiga",
        "pencuri_mundur": "kaget", "anak_sakit": "sedih",
        "mangkuk_cu": "haru", "mangkuk_kosong_cu": "sedih",
        "sinta_makan": "haru", "anak_sandal_jalan": "tertawa",
        "sawah_hidup": "tertawa", "jumat_jejak": "curiga",
        "heran_pintu": "kaget", "ajari_sandal": "biasa",
        "anak_jalan": "biasa", "anak_berangkat": "biasa",
    }
    for nama_a in cast:
        if nama_a in AM:
            # kunci siku Rusli: tekuk maks 20 derajat searah wajar,
            # tidak menyamping/berbalik (audit semua frame)
            d_ = G._parts(AM[nama_a])
            for k_ in ("siku_kiri", "siku_kanan"):
                if k_ in d_:
                    x_ = math.degrees(d_[k_].rotation_euler.x)
                    d_[k_].rotation_euler = (
                        math.radians(max(-20.0, min(0.0, x_))), 0, 0)
            terapkan_alis(AM[nama_a],
                          BROW_JENIS.get(jenis, "biasa"), tg)
    for nama_a in cast:  # lip-sync sesudah pose; narasi amp 0
        if nama_a in AM:
            G.set_lipsync(AM[nama_a], amp_lipsync(nama_a, tg))
    aset_update(jenis, t, tg, u)
    pos = kamera_anim(gc, u, loc, target, lens, jenis, tg,
                      (s1 - s0 + 1) / FPS)
    return nama, jenis, cast, pos

def render(f0, f1, outdir, samples=16, lebar=720):
    if os.environ.get("QA_CEPAT"):
        scene.cycles.use_denoising = False
        scene.cycles.max_bounces = 1
        scene.cycles.transparent_max_bounces = 1
        scene.cycles.adaptive_threshold = 0.2
        scene.cycles.use_light_tree = False
    scene.cycles.samples = samples
    scene.render.resolution_x = lebar
    scene.render.resolution_y = int(lebar * 16 / 9)
    os.makedirs(outdir, exist_ok=True)
    tl = timeline(); total = tl[-1][9]
    print("TOTAL_FRAME", total, "TIMELINE",
          "final" if _bobot_final() else "bobot-animasi", flush=True)
    aktif = [None]
    for f in range(f0, min(f1, total) + 1):
        nama = siapkan(f, tl, aktif)[0]
        scene.frame_set(f)
        scene.render.filepath = os.path.join(outdir, f"f{f:05d}.png")
        bpy.ops.render.render(write_still=True)
        print("FRAME", f, nama, flush=True)

def audit():
    tl = timeline(); aktif = [None]
    for x in tl:
        nama, jenis, cast = x[0], x[1], x[2]
        fmid = (x[8] + x[9]) // 2
        pos = siapkan(fmid, tl, aktif)[3]
        pos2 = siapkan(min(fmid + 12, x[9]), tl, aktif)[3]
        siapkan(fmid, tl, aktif)
        titik = [(n, AM[n].location.xy) for n in cast if n in AM]
        if POCONG and not POCONG.hide_render:
            titik.append(("pocong", POCONG.location.xy))
        dmin, pasangan = 99.0, ""
        for i in range(len(titik)):
            for j in range(i + 1, len(titik)):
                d = (Vector(titik[i][1]) - Vector(titik[j][1])).length
                if d < dmin:
                    dmin, pasangan = d, f"{titik[i][0]}~{titik[j][0]}"
        gigi = sum(1 for o in GIGI_BLUSH if not o.hide_render)
        def sidik():
            vals = []
            for n in cast:
                if n in AM:
                    d = G._parts(AM[n])
                    vals += [round(math.degrees(
                        d[k].rotation_euler.x), 1) for k in
                        ("lengan_kiri", "lengan_kanan", "kepala",
                         "kaki_kiri", "kaki_kanan")]
                    vals.append(round(AM[n].location.x, 3))
                    vals.append(round(AM[n].location.y, 3))
            for c, _l, _r in BELUT_AWAL:
                if BELUT_L and not BELUT_L.hide_render:
                    vals.append(round(math.degrees(c.rotation_euler.z), 1))
            if SANDAL_D and not SANDAL_D.hide_render and SEBELAH_D:
                vals.append(round(SEBELAH_D[0].location.y, 3))
                vals.append(round(SEBELAH_D[0].location.z, 3))
            if POCONG and not POCONG.hide_render:
                vals.append(round(POCONG.location.x, 3))
                vals.append(round(POCONG.location.z, 3))
            return vals
        s1v = sidik()
        siapkan(min(fmid + 13, x[9]), tl, aktif)
        s2v = sidik()
        siapkan(fmid, tl, aktif)
        berubah = sum(1 for a, b in zip(s1v, s2v) if abs(a - b) > 0.02)
        print(f"AUDIT {nama} jarak_min={dmin:.2f} {pasangan} "
              f"cam_gerak={(pos2 - pos).length:.3f} gigi_blush={gigi} "
              f"pose_berubah={berubah}/{len(s1v)}", flush=True)
    # gate jalan melangkah nyata: cadence/stride/kecepatan terukur
    for nama, aktor in (("02a_anak_mengaji_datang_pematang", BI),
                        ("11c_pencuri_belut_mundur_takut", AG),
                        ("06a_darto_magrib_berangkat_sawah", D),
                        ("07c_bayangan_besar_melangkah_pematang", D),
                        ("10a_darto_melangkah_lumpur_tidak_tenggelam", D),
                        ("12a_belut_bukan_untuk_dijual", D),
                        ("14c_anak_tertawa_melangkah_lumpur", BI),
                        ("15b_anak_berani_berangkat_mengaji", BI),
                        ("15c_sawah_hidup_anak_lewat_pematang", BI)):
        x = next(s for s in tl if s[0] == nama)
        dur = (x[9] - x[8] + 1) / FPS
        p0 = posisi_aktor(x[1], aktor, 0.0)
        p1 = posisi_aktor(x[1], aktor, 1.0)
        jarak = math.dist(p0[:2], p1[:2])
        kec = jarak / dur
        print(f"JALAN {nama} {aktor} jarak={jarak:.2f}m dur={dur:.2f}dtk "
              f"kecepatan={kec:.3f}m/dtk stride=0.55m "
              f"cadence={kec / 0.55:.3f}langkah/dtk "
              f"pos_awal=({p0[0]:.2f},{p0[1]:.2f}) "
              f"pos_akhir=({p1[0]:.2f},{p1[1]:.2f})", flush=True)
        for frac in (0.30, 0.42, 0.55, 0.67):
            f = int(x[8] + frac * (x[9] - x[8]))
            siapkan(f, tl, aktif)
            d = G._parts(AM[aktor])
            print(f"LANGKAH {nama} {aktor} f{f} "
                  f"kaki_kiri={math.degrees(d['kaki_kiri'].rotation_euler.x):.0f} "
                  f"kaki_kanan={math.degrees(d['kaki_kanan'].rotation_euler.x):.0f} "
                  f"lutut_kiri={math.degrees(d['lutut_kiri'].rotation_euler.x):.0f} "
                  f"lutut_kanan={math.degrees(d['lutut_kanan'].rotation_euler.x):.0f} "
                  f"x={AM[aktor].location.x:.2f} "
                  f"y={AM[aktor].location.y:.2f}", flush=True)
    # kontinuitas posisi antar-shot se-adegan
    for a, b, aktor in (("07c_bayangan_besar_melangkah_pematang",
                         "08a_reveal_darto_senter_ember", D),
                        ("02a_anak_mengaji_datang_pematang",
                         "02b_anak_mundur_kaget_jejak", BI),
                        ("06a_darto_magrib_berangkat_sawah",
                         "06b_ember_senter_kecil_cu", D),
                        ("15b_anak_berani_berangkat_mengaji",
                         "15c_sawah_hidup_anak_lewat_pematang", BI)):
        xa = next(s for s in tl if s[0] == a)
        xb = next(s for s in tl if s[0] == b)
        pa = posisi_aktor(xa[1], aktor, 1.0)
        pb = posisi_aktor(xb[1], aktor, 0.0)
        print(f"KONTINU {a}->{b} {aktor} "
              f"akhir=({pa[0]:.2f},{pa[1]:.2f}) "
              f"awal_berikut=({pb[0]:.2f},{pb[1]:.2f}) "
              f"selisih={math.dist(pa[:2], pb[:2]):.2f}m", flush=True)
    for aktor, daftar in LIPSYNC.items():
        for mulai, digit in daftar:
            aktif_n = sum(1 for c in digit if int(c) / 9.0 > 0.07)
            transisi = sum(1 for a, b in zip(digit, digit[1:])
                           if (int(a) > 0) != (int(b) > 0))
            print(f"LIPSYNC {aktor} mulai={mulai} frame={len(digit)} "
                  f"aktif={aktif_n} transisi={transisi}", flush=True)
    for shot_nama, t_off in (("03a_bima_dialog_jejak_siapa_cu", 0.55),
                             ("09a_darto_dialog_tidak_tenggelam_cu", 0.55),
                             ("01b_jejak_raksasa_pematang_cu", 0.5),
                             ("14c_anak_tertawa_melangkah_lumpur", 0.5)):
        f = int(T(shot_nama, 0) * FPS + t_off * FPS)
        nama_f, jenis_f, cast_f, _ = siapkan(f, tl, aktif)
        for n in ("anak_bima", "darto"):
            if n not in AM:
                continue
            mulut = [c for c in AM[n].children_recursive
                     if c.name.split('.')[0] == "mulut_lipsync"]
            m = mulut[0] if mulut else None
            print(f"LIPSYNC_FRAME f{f} {nama_f} {n} cast={n in cast_f} "
                  f"amp={amp_lipsync(n, f / FPS):.2f} "
                  f"mulut_tampil={bool(m) and not m.hide_render} "
                  f"skala_z={m.scale.z:.3f}" if m else
                  f"LIPSYNC_FRAME f{f} {nama_f} {n} mulut_tidak_ada",
                  flush=True)
    # --- audit standar referensi semua frame (Rusli revisi) ---
    durasi_shot = [(x[9] - x[8] + 1) / FPS for x in tl]
    print(f"RITME shot min={min(durasi_shot):.2f}dtk "
          f"maks={max(durasi_shot):.2f}dtk "
          f"median={sorted(durasi_shot)[len(durasi_shot)//2]:.2f}dtk "
          f"reaksi_cepat<1.6dtk={sum(1 for d in durasi_shot if d < 1.6)} "
          f"penjelasan>3.5dtk={sum(1 for d in durasi_shot if d > 3.5)}",
          flush=True)
    siku_maks, siku_samping, siku_n, siku_buruk = 0.0, 0, 0, None
    hashes = []
    for f in range(1, TOTAL_FRAME + 1):
        nama_f, jenis_f, cast_f, pos_f = siapkan(f, tl, aktif)
        bagian = [tuple(round(v, 4) for v in cam.location),
                  tuple(round(v, 4) for v in cam.rotation_euler),
                  round(cam.data.lens, 3)]
        for n in sorted(cast_f):
            if n not in AM:
                continue
            r = AM[n]; d = _parts(r) if False else G._parts(r)
            bagian.append(tuple(round(v, 4) for v in r.location))
            for k in ("badan", "kepala", "lengan_kiri", "lengan_kanan",
                      "kaki_kiri", "kaki_kanan"):
                if k in d:
                    bagian.append(tuple(round(v, 4)
                                        for v in d[k].rotation_euler))
            for side in ("kiri", "kanan"):
                k = "siku_" + side
                if k not in d:
                    continue
                rx, ry, rz = (math.degrees(v)
                              for v in d[k].rotation_euler)
                siku_n += 1
                if abs(ry) > 0.5 or abs(rz) > 0.5:
                    siku_samping += 1
                if abs(rx) > siku_maks:
                    siku_maks = abs(rx)
                    siku_buruk = (f, nama_f, n, side, round(rx, 1))
        hashes.append(hash(tuple(bagian)))
    diam = sum(1 for x_, y_ in zip(hashes, hashes[1:]) if x_ == y_)
    print(f"AUDIT_SIKU_SEMUA_FRAME n={siku_n} "
          f"tekuk_maks_deg={siku_maks:.1f} menyamping={siku_samping} "
          f"terburuk={siku_buruk}", flush=True)
    print(f"FRAME_DIAM {diam}/{len(hashes)-1} = "
          f"{diam/max(1,len(hashes)-1)*100:.2f}% (referensi 1.79%)",
          flush=True)
    print(f"ALIS_VARIASI {len(ALIS_DIPAKAI)} {sorted(ALIS_DIPAKAI)}",
          flush=True)
    # BVH jilbab SEMUA frame pemakai hijab (bukan pose uji)
    from mathutils.bvhtree import BVHTree
    def pohon(obj, dg_):
        ev = obj.evaluated_get(dg_)
        me = ev.to_mesh(); mw = ev.matrix_world
        verts = [mw @ v.co for v in me.vertices]
        polys = [tuple(p.vertices) for p in me.polygons]
        ev.to_mesh_clear()
        return BVHTree.FromPolygons(verts, polys)
    LAWAN = ("torso", "torso_garis", "kancing", "bahu",
             "lengan_atas_stick", "lengan_bawah_stick", "tangan",
             "lengan_stick_atas", "lengan_stick_bawah", "siku_bola",
             "rok", "rok_pinggang", "rok_lis_bawah")
    tembus, diperiksa = [], 0
    _sig_jilbab = {}
    for x in tl:
        for fmid in range(x[8], x[9] + 1):
            siapkan(fmid, tl, aktif)
            bpy.context.view_layer.update()
            dg = bpy.context.evaluated_depsgraph_get()
            for n in x[2]:
                if n not in AM:
                    continue
                root = AM[n]
                jilbab = [c for c in root.children_recursive
                          if c.name.split('.')[0].startswith("jilbab")
                          and c.type == 'MESH' and not c.hide_render]
                if not jilbab:
                    continue
                # semua pose gerak: lewati hanya frame dengan
                # transform persis sama dengan yang sudah diaudit
                d_ = G._parts(root)
                sig = (tuple(round(v, 3) for v in root.location),
                       tuple(round(v, 3) for v in root.rotation_euler),
                       tuple(round(math.degrees(d_[k].rotation_euler.x), 1)
                             for k in ("badan", "kepala", "lengan_kiri",
                                       "lengan_kanan") if k in d_))
                if _sig_jilbab.get(n) == sig:
                    continue
                _sig_jilbab[n] = sig
                diperiksa += 1
                lawan = [c for c in root.children_recursive
                         if c.name.split('.')[0] in LAWAN
                         and c.type == 'MESH' and not c.hide_render]
                pj = {o.name: pohon(o, dg) for o in jilbab}
                for o in lawan:
                    if all((o.matrix_world.translation
                            - j.matrix_world.translation).length > 1.1
                           for j in jilbab):
                        continue
                    t_ = pohon(o, dg)
                    for j in jilbab:
                        cnt = len(pj[j.name].overlap(t_))
                        if cnt:
                            tembus.append((x[0], fmid, n, j.name,
                                           o.name, cnt))
    print("AUDIT_JILBAB_SEMUA_FRAME DIPERIKSA", diperiksa,
          "TEMBUS", len(tembus), tembus[:20], flush=True)
    print("AUDIT_TOTAL_FRAME", tl[-1][9], "SHOT", len(tl),
          "DETIK", round(TOTAL_DETIK, 2), flush=True)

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
    print("TOTAL_FRAME", tl[-1][9], "SHOT", len(tl), "TIMELINE",
          "final" if _bobot_final() else "bobot-animasi")
    for x in tl:
        print("SHOTRANGE", x[0], x[8], x[9])
print("ANIMASI_SELESAI")
