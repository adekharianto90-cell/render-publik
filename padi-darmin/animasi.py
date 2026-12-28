#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Animasi produksi 'Petak Sawah yang Selalu Kosong' (Pak Darmin).

40 shot / 10 adegan still v3 x 4 subshot @24fps 720x1280, render
frame range dari slim_padi_darmin.blend (GitHub Actions chunk /
lokal QA). Cast/pose kunci/kamera dasar = still_padi_darmin_v3.py
yang disetujui: warga v3 manusia (karakter_desa_claude_v3),
bambu_nyata, lumpur_pematang_nyata, dunia desa asli Sei Rotan.

Gerak pose-to-pose cekatan ala Bebek pertama (perintah pengguna
28 Des 2026): pose kunci jelas terbaca, transisi tegas dengan
antisipasi (-10%) -> overshoot (+7%) -> tahan napas halus, siku
hanya menekuk searah alami 0..-100 (dijepit modul v3 + gerbang).
Gerakan HANYA yang penting sesuai narasi: menunjuk petak, dialog
berhadapan mulut bergerak saat dialog (envelope VO bila ada,
fallback pola suku kata; narasi mulut tertutup), ukur air tongkat
bambu, menunjuk sumbatan, tanam bibit, gotong royong cangkul,
anak sekolah melangkah nyata. Pendukung diam wajar (napas +
menoleh seperlunya), tanpa melambai/tertawa tak ternarasi.
Kamera: hard cut antar subshot + dolly-in halus 4%; shot02
take-off drone kampung dan shot10 drone naik penutup kamera
bergerak kontinu melintasi subshot-nya.

Checklist paten 4 istilah selektif (28 Des 2026): (1) Procedural
Noise+Bump Mapping lumpur/pematang (modul LP) + bambu; (2)
Directional Shadow matahari pagi (sun sudut kecil, bayangan
searah jelas); (3) Emissive Bloom lampu warung/pos seperlunya
(emissive + compositor glare ambang tinggi bila tersedia);
(4) Ambient Occlusion kontak (world AO faktor kecil). Palette
kartun tidak bergeser: view transform Standard, bukan ACES/AgX.

Timeline: produksi/timeline.json final 40 shot/2303 frame
(kolom still per shot + PETA_VISUAL untuk dialog berhadapan),
else dummy placeholder 10 still x 4 subshot di bawah ini.
Envelope lip-sync:
qa/envelope_lipsync.json / envelope_lipsync.json bila ada
(format {aktor:[[frame_mulai_0based, digit_string]]}).

Audit: mode audit = gerbang siku v3 + anti-tembus Claude pada
frame kunci SEMUA shot sebelum render penuh; temuan = perbaiki,
jangan render.

Mode: render S E OUT [samples] [lebar] | qa OUT SAMPLES LEBAR F...
      audit | total        (frame CLI 1-based, timeline 0-based)
Dependensi staging GitHub (salin sejajar animasi.py):
karakter_desa_claude_v3.py, gerbang_v3.py, audit_anti_tembus.py,
kampung_toolkit_claude.py, bambu_nyata.py, lumpur_pematang_nyata.py
+ slim_padi_darmin.blend (+ timeline.json/envelope bila final).
"""
import json, math, os, random, sys
import bpy
from mathutils import Vector

BASE = os.path.dirname(os.path.abspath(__file__))
for _p in (BASE, os.path.dirname(BASE),
           os.path.dirname(os.path.dirname(BASE)),
           os.path.join(os.path.dirname(os.path.dirname(BASE)),
                        "karakter-claude"),
           os.path.expanduser("~/workspace/desa-tetap/karakter-claude"),
           os.path.expanduser("~/workspace/desa-tetap"),
           os.path.expanduser("~/workspace/audit-anti-tembus")):
    if _p not in sys.path:
        sys.path.insert(0, _p)
import karakter_desa_claude_v3 as K
import gerbang_v3 as G3
import bambu_nyata as BN
import lumpur_pematang_nyata as LP

FPS = 24
sc = bpy.context.scene
sc.render.engine = "CYCLES"
sc.render.use_persistent_data = False
sc.cycles.use_adaptive_sampling = True
sc.cycles.adaptive_threshold = 0.05
sc.cycles.max_bounces = 3
sc.cycles.transparent_max_bounces = 64
sc.cycles.use_denoising = True
sc.cycles.use_light_tree = False
sc.view_settings.view_transform = "Standard"  # palette terkunci
sc.render.fps = FPS
sc.render.resolution_x, sc.render.resolution_y = 720, 1280
sc.render.image_settings.file_format = "PNG"

# ---------- timeline / dummy placeholder ----------
# (id, detik, aktor_dialog|None, teks placeholder)
_DUMMY = [
    ("01a_hook_petak_kosong", 3.0, None, "Petak sawah Pak Darmin selalu kosong."),
    ("01b_darmin_tunjuk_petak", 2.5, None, "Padahal petak tetangga sudah hijau semua."),
    ("01c_lumpur_petak_cu", 2.5, None, "Lumpurnya basah, tapi belum ditanami."),
    ("01d_jali_heran", 2.5, None, "Pak Jali heran melihatnya."),
    ("02a_takeoff_drone", 3.0, None, "Dari atas, kampung Sei Rotan terlihat ramai."),
    ("02b_drone_sawah_kampung", 2.5, None, "Sawah, saluran, dan rumah warga berderet."),
    ("02c_drone_petak_darmin", 2.5, None, "Hanya petak Darmin yang masih kosong."),
    ("02d_drone_warga_pematang", 2.5, None, "Warga berkumpul di pematang."),
    ("03a_gotong_royong_warung", 3.0, None, "Pagi itu warga berkumpul dekat warung."),
    ("03b_anak_sekolah_jalan", 2.5, None, "Anak-anak berangkat sekolah melewati mereka."),
    ("03c_darmin_pimpin_warga", 2.5, None, "Darmin mengajak warga memperbaiki irigasi dulu."),
    ("03d_warga_siap_kerja", 2.5, None, "Cangkul dan ember sudah siap."),
    ("04a_dialog_darmin_tunda", 3.0, "darmin", "Saya tunda tanam tujuh hari, Jali."),
    ("04b_dialog_jali_tanya", 2.5, "jali", "Kenapa ditunda, Min?"),
    ("04c_dialog_darmin_irigasi", 3.0, "darmin", "Airnya belum rata, bibit bisa mati."),
    ("04d_dialog_jali_setuju", 2.5, "jali", "Kalau begitu kita perbaiki salurannya."),
    ("05a_ukur_air_bambu", 3.0, None, "Darmin mengukur air dengan tongkat bambu beruas."),
    ("05b_bambu_masuk_air", 2.5, None, "Tanda merahnya menunjukkan tinggi air."),
    ("05c_patok_tali_cu", 2.5, None, "Patok dan tali jadi penanda tetapnya."),
    ("05d_jali_lihat_ukuran", 2.5, None, "Air di petak ini ternyata paling rendah."),
    ("06a_saluran_tersumbat", 3.0, None, "Penyebabnya saluran yang tersumbat lumpur."),
    ("06b_darmin_tunjuk_sumbatan", 2.5, None, "Darmin menunjuk gumpalan lumpur dan ranting."),
    ("06c_sumbatan_cu", 2.5, None, "Air tertahan, tidak mengalir ke petaknya."),
    ("06d_jali_kaget_sumbatan", 2.5, None, "Pantas saja petaknya selalu kekeringan."),
    ("07a_tanam_bibit_25cm", 3.0, None, "Sesudah air rata, Darmin mulai menanam."),
    ("07b_jarak_25cm", 2.5, None, "Jarak tanamnya dua puluh lima senti."),
    ("07c_simpul_merah_cu", 2.5, None, "Simpul merah pada tali jadi patokannya."),
    ("07d_satu_dua_bibit", 2.5, None, "Satu lubang hanya satu sampai dua bibit."),
    ("08a_padi_tumbuh_seragam", 3.0, None, "Beberapa minggu kemudian padinya tumbuh seragam."),
    ("08b_darmin_tunjuk_padi", 2.5, None, "Barisannya rapi, hijaunya merata."),
    ("08c_padi_hijau_cu", 2.5, None, "Tidak ada lagi petak yang kosong."),
    ("08d_warga_lihat_hasil", 2.5, None, "Warga ikut senang melihat hasilnya."),
    ("09a_warga_bersihkan_irigasi", 3.0, None, "Sejak itu warga rajin membersihkan irigasi."),
    ("09b_cangkul_gotong_royong", 2.5, None, "Mereka mencangkul lumpur bersama-sama."),
    ("09c_ember_air_jernih", 2.5, None, "Air saluran mengalir jernih lagi."),
    ("09d_saluran_bersih_wide", 2.5, None, "Gotong royong membuat air sampai ke semua petak."),
    ("10a_drone_naik_petak_hijau", 3.0, None, "Petak yang dulu kosong kini hijau."),
    ("10b_drone_kampung_sawah", 2.5, None, "Sawah dan kampung terlihat menyatu."),
    ("10c_drone_warga_pematang", 2.5, None, "Darmin dan warga berdiri di pematang."),
    ("10d_drone_penutup", 3.0, None, "Menunda sebentar demi air yang rata, hasilnya nyata."),
]

def _timeline():
    cand = os.path.join(BASE, "timeline.json")
    if os.path.exists(cand):
        tl = json.load(open(cand))
        return tl["shots"], tl["total_frame"], "timeline.json"
    shots, f = [], 0
    for sid, detik, aktor, teks in _DUMMY:
        n = int(round(detik * FPS))
        shots.append({"id": sid, "start_frame": f, "end_frame": f + n,
                      "frame_count": n, "dialog": aktor is not None,
                      "aktor": aktor or "narator", "teks_vo": teks})
        f += n
    return shots, f, "dummy-placeholder"

SHOTS_TL, TOTAL, TL_SRC = _timeline()

# Peta visual timeline final (40 shot/24 beat, kolom still timeline):
# ikuti still per shot, kecuali dialog wajib berhadapan (06/07/11/
# 17/18 -> adegan04 sub sesuai pembicara), perbaiki saluran =
# gotong royong cangkul (13a -> 09), air tenang = saluran jernih
# terukur (14a -> 05, bukan sumbatan 06). Nilai (adegan, sub 0-3).
PETA_VISUAL = {
    "01a": ("01", 0), "01b": ("01", 1), "02a": ("02", 0),
    "02b": ("02", 1), "03a": ("02", 2), "03b": ("03", 1),
    "04a": ("03", 0), "04b": ("03", 2), "05a": ("03", 3),
    "05b": ("01", 2), "06a": ("04", 1), "07a": ("04", 0),
    "08a": ("05", 0), "08b": ("05", 1), "09a": ("05", 2),
    "09b": ("06", 3), "10a": ("06", 0), "11a": ("04", 2),
    "11b": ("06", 1), "12a": ("06", 0), "12b": ("06", 2),
    "13a": ("09", 0), "13b": ("01", 3), "14a": ("05", 3),
    "15a": ("07", 0), "15b": ("07", 1), "16a": ("07", 2),
    "17a": ("04", 3), "18a": ("04", 2), "19a": ("08", 0),
    "19b": ("08", 1), "20a": ("08", 2), "20b": ("08", 3),
    "21a": ("09", 2), "21b": ("09", 3), "22a": ("10", 0),
    "23a": ("10", 1), "23b": ("10", 2), "24a": ("10", 3),
    "24b": ("10", 3),
}
def _kelompok():
    grup, hitung = {}, {}
    for s in SHOTS_TL:
        if TL_SRC == "timeline.json" and s["id"][:3] in PETA_VISUAL:
            kunci, sub = PETA_VISUAL[s["id"][:3]]
        elif s.get("still") in ("01", "02", "03", "04", "05",
                                "06", "07", "08", "09", "10"):
            kunci = s["still"]
            sub = hitung.get(kunci, 0) % 4
        else:  # dummy placeholder 10 still x 4 subshot
            kunci = s["id"][:2]
            sub = hitung.get(kunci, 0) % 4
        hitung[kunci] = hitung.get(kunci, 0) + 1
        s["_adegan"], s["_sub"] = kunci, sub
        grup.setdefault(kunci, []).append(s)
    return grup
GRUP = _kelompok()

def _envelope():
    for cand in (os.path.join(BASE, "qa", "envelope_lipsync.json"),
                 os.path.join(BASE, "envelope_lipsync.json")):
        if os.path.exists(cand):
            return json.load(open(cand)), os.path.basename(
                os.path.dirname(cand)) + "/envelope_lipsync.json"
    return {}, "fallback-pola"
ENV, ENV_SRC = _envelope()

def amp(pendek, frame, shot=None):
    """Envelope VO asli bila ada; fallback pola suku kata hanya
    pada shot dialog aktor itu. Narasi selalu 0 (mulut tertutup)."""
    for kunci in (pendek, "pak_" + pendek, "PD_" + pendek,
                  pendek.capitalize()):
        for mulai, digit in ENV.get(kunci, ()):
            if mulai <= frame < mulai + len(digit):
                return int(digit[frame - mulai]) / 9.0
    if ENV:
        return 0.0
    if shot is not None and shot.get("dialog") \
            and shot.get("aktor") == pendek:
        lokal = frame - shot["start_frame"]
        gerbang = 1.0 if (lokal // 3) % 4 != 3 else 0.12
        return gerbang * (0.35 + 0.6 * abs(math.sin(lokal * 0.85)))
    return 0.0

# ---------- dunia: sembunyikan warga lama/hantu/cerita lain ----------
for o in list(sc.objects):
    if o.name.startswith(("AM_", "HE", "WL_", "DS_", "RM_", "BL_",
                          "KJ3_")) \
            or "pocong" in o.name.lower() \
            or "kuntilanak" in o.name.lower() \
            or "jejak" in o.name.lower() \
            or "ikan" in o.name.lower() \
            or "anjing" in o.name.lower() \
            or "kunang" in o.name.lower() \
            or "batu_scan" in o.name.lower() \
            or o.name.split('.')[0] == "gigi" \
            or "blush" in o.name.lower() \
            or o.name == "Matahari_Hangat":
        for c in [o] + list(o.children_recursive):
            c.hide_render = True
for o in list(sc.objects):  # daun singkong menghalangi raycast audit
    if "singkong" in o.name.lower():
        bpy.data.objects.remove(o, do_unlink=True)

# cahaya pagi: Directional Shadow (sun sudut kecil, searah jelas)
for nm, en, rot, sudut in (
        ("pd_sun", 3.4, (math.radians(55), 0, math.radians(35)), 0.008),
        ("pd_fill", 1.4, (math.radians(65), 0, math.radians(-70)), 0.05)):
    ld = bpy.data.lights.new(nm, "SUN")
    ld.energy, ld.angle = en, sudut
    lo = bpy.data.objects.new(nm, ld)
    sc.collection.objects.link(lo)
    lo.rotation_euler = rot
if sc.world:
    sc.world.use_nodes = True
    nt = sc.world.node_tree
    nt.nodes.clear()
    bg = nt.nodes.new("ShaderNodeBackground")
    bg.inputs[0].default_value = (0.45, 0.70, 0.98, 1)  # langit pagi still v3
    bg.inputs[1].default_value = 0.9
    out = nt.nodes.new("ShaderNodeOutputWorld")
    nt.links.new(bg.outputs[0], out.inputs[0])
    # Ambient Occlusion kontak selektif (faktor kecil, palette aman)
    try:
        ls = sc.world.light_settings
        ls.ao_factor = 0.35  # Cycles AO kontak (0 = mati)
        ls.distance = 0.8
        print("AO_KONTAK factor=0.35 distance=0.8", flush=True)
    except Exception as e:
        print("AO_TIDAK_TERSEDIA", repr(e), flush=True)

# Emissive Bloom selektif: lampu warung/pos dekat shot03 menyala
# emissive + glare compositor ambang tinggi (hanya emissive mekar)
def _emissive_bloom():
    mat = K._mat((1.0, 0.72, 0.35), 0.4, glow=2.5)
    n = 0
    for o in sc.objects:
        if o.type == "MESH" and not o.hide_render \
                and any(k in o.name.lower()
                        for k in ("bohlam", "lampu_warung", "lampu_pos")) \
                and (o.matrix_world.translation.xy
                     - Vector((-4.5, -18.5))).length < 9:
            o.data.materials.clear()
            o.data.materials.append(mat)
            n += 1
    glare = "tidak"
    try:
        sc.use_nodes = True
        nt = sc.node_tree
        nt.nodes.clear()
        rl = nt.nodes.new("CompositorNodeRLayers")
        gl = nt.nodes.new("CompositorNodeGlare")
        try:
            gl.glare_type = "BLOOM"
        except Exception:
            gl.glare_type = "FOG_GLOW"
        gl.threshold = 1.0
        gl.mix = -0.85
        comp = nt.nodes.new("CompositorNodeComposite")
        nt.links.new(rl.outputs["Image"], gl.inputs["Image"])
        nt.links.new(gl.outputs["Image"], comp.inputs["Image"])
        glare = gl.glare_type
    except Exception as e:
        print("GLARE_TIDAK_TERSEDIA", repr(e), flush=True)
    print("EMISSIVE_BLOOM lampu=%d glare=%s" % (n, glare), flush=True)
_emissive_bloom()

# Procedural Noise+Bump pada bambu (lumpur/pematang sudah di LP):
# material bersama ruas/buku/daun bambu diberi bump noise halus
def _bump_bambu(objs):
    """objs: prop bambu setup terbangun; materialnya saja yang dibump."""
    mats = {m for o in objs if o.type == "MESH"
            for m in o.data.materials if m}
    n = 0
    for m in mats:
        if not m.use_nodes or m.get("pd_bump"):
            continue
        bs = [x for x in m.node_tree.nodes
              if x.type == "BSDF_PRINCIPLED"]
        if not bs or bs[0].inputs["Normal"].links:
            continue
        nt = m.node_tree
        tex = nt.nodes.new("ShaderNodeTexCoord")
        noise = nt.nodes.new("ShaderNodeTexNoise")
        noise.inputs["Scale"].default_value = 14.0
        noise.inputs["Detail"].default_value = 4.0
        bmp = nt.nodes.new("ShaderNodeBump")
        bmp.inputs["Strength"].default_value = 0.35
        bmp.inputs["Distance"].default_value = 0.02
        nt.links.new(tex.outputs["Object"], noise.inputs["Vector"])
        nt.links.new(noise.outputs["Fac"], bmp.inputs["Height"])
        nt.links.new(bmp.outputs["Normal"], bs[0].inputs["Normal"])
        m["pd_bump"] = True
        n += 1
    return n

cam_data = bpy.data.cameras.new("cam_pd")
cam = bpy.data.objects.new("cam_pd", cam_data)
sc.collection.objects.link(cam)
sc.camera = cam

# ---------- pose kunci (derajat; siku hanya X negatif 0..-100) ----------
DIAM = {}
TUNJUK_R = {"pinggang": (4, 0, 0), "kepala": (6, 0, 0),
            "bahu_R": (-72, 0, 0), "siku_R": (-12, 0, 0)}
TUNJUK_R_TEGAS = {"pinggang": (7, 0, -4), "kepala": (8, 0, 0),
                  "bahu_R": (-80, 0, 0), "siku_R": (-8, 0, 0),
                  "bahu_L": (10, 14, 0), "siku_L": (-30, 0, 0)}
LIHAT_BAWAH = {"pinggang": (10, 0, 0), "kepala": (17, 0, 0)}
NOLEH_KIRI = {"kepala": (2, 0, 15)}
NOLEH_KANAN = {"kepala": (2, 0, -15)}
KAGET_RINGAN = {"pinggang": (-6, 0, 0), "kepala": (-6, 0, 0),
                "bahu_L": (-20, 24, 0), "siku_L": (-58, 0, 0),
                "bahu_R": (-20, -24, 0), "siku_R": (-58, 0, 0)}
BICARA_GESTUR = {"pinggang": (3, 0, 0), "kepala": (2, 0, 0),
                 "bahu_R": (-38, 10, 0), "siku_R": (-72, 0, 0),
                 "bahu_L": (-8, 12, 0), "siku_L": (-24, 0, 0)}
BICARA_TUNJUK = {"pinggang": (5, 0, 0), "kepala": (3, 0, 0),
                 "bahu_R": (-64, 6, 0), "siku_R": (-18, 0, 0)}
DENGAR = {"kepala": (3, 0, 7), "bahu_L": (-8, 12, 0),
          "siku_L": (-26, 0, 0), "bahu_R": (-8, -12, 0),
          "siku_R": (-26, 0, 0)}

def _pose(k, spec):
    p = K._pose_dasar(k)
    for nm, rot in (spec or {}).items():
        if nm == "turun":
            p["z"] -= rot
        else:
            p[nm] = [math.radians(v) for v in rot]
    return p

def _napas(p, f, fase=0.0, kuat=1.0):
    p = {n: (v if n == "z" else list(v)) for n, v in p.items()}
    g = math.sin((f / FPS) * 2 * math.pi * 0.28 + fase)
    p["dada"][0] += math.radians(-1.1 * kuat) * g
    p["kepala"][0] += math.radians(0.8 * kuat) * g
    return p

def _transisi(k, f0, f1, prev, target, fase=0.0):
    """Pose-to-pose cekatan: antisipasi -> overshoot -> tahan napas.
    Kunci di f0 (prev), f0+3 (-10%), f0+10 (+7%), f0+15 (target),
    lalu napas tiap 12 frame s/d f1. Siku dijepit K._terapkan."""
    K._terapkan(k, prev, f0)
    K._terapkan(k, K._campur(prev, target, -0.10), f0 + 3)
    K._terapkan(k, K._campur(prev, target, 1.07), f0 + 10)
    K._terapkan(k, target, f0 + 15)
    f = f0 + 27
    while f < f1:
        K._terapkan(k, _napas(target, f, fase), f)
        f += 12
    K._terapkan(k, _napas(target, f1, fase), f1)

def _kerja(k, f0, f1, params, amp_sub, batas_sub, fase=0.0):
    """Siklus kerja membungkuk (cangkul/tanam/ukur): pinggang+bahu+
    siku berayun sefase, amplitudo per subshot berubah halus.
    params=(pinggang,bahu,siku,kepala) derajat pose tengah."""
    ping, bahu, siku, kep = params
    def amp_di(f):
        for i, (a, b) in enumerate(batas_sub):
            if a <= f < b:
                amp = amp_sub[min(i, len(amp_sub) - 1)]
                if i + 1 < len(batas_sub) and b - f < 12:
                    nxt = amp_sub[min(i + 1, len(amp_sub) - 1)]
                    amp = amp + (nxt - amp) * (1 - (b - f) / 12)
                return amp
        return amp_sub[-1]
    f = f0
    while f <= f1:
        s = math.sin(2 * math.pi * (f - f0) / 36.0 + fase)  # 1,5 dtk/siklus
        a = amp_di(f)
        spec = {"pinggang": (ping + 9 * a * s, 0, 0),
                "dada": (ping * 0.35 + 3 * a * s, 0, 0),
                "kepala": (kep + 4 * a * s, 0, 0),
                "bahu_L": (bahu - 13 * a * s, 6, 0),
                "bahu_R": (bahu - 13 * a * s, -6, 0),
                "siku_L": (max(-100, siku - 16 * a * s), 0, 0),
                "siku_R": (max(-100, siku - 16 * a * s), 0, 0),
                "turun": 0.002}
        K._terapkan(k, _pose(k, spec), f)
        f += 6
    return amp_di

def _ekspresi_sub(k, daftar_eks, batas_sub):
    """Ekspresi per subshot, transisi tegas 6 frame di awal subshot."""
    prev = daftar_eks[0]
    for i, (a, b) in enumerate(batas_sub):
        eks = daftar_eks[min(i, len(daftar_eks) - 1)]
        if i == 0:
            K.ekspresi(k, eks, a)
        else:
            K.ekspresi(k, prev, a + 2)
            K.ekspresi(k, eks, a + 8)
        prev = eks

def _mulut(k, pendek, shots):
    """Mulut bergerak HANYA saat dialog aktor ini (envelope/fallback);
    kunci 0 di awal/akhir tiap shot agar narasi tertutup."""
    kunci = k.muka.data.shape_keys.key_blocks["buka"]
    for s in shots:
        a, b = s["start_frame"] + 1, s["end_frame"]  # frame Blender 1-based
        for f in range(a, b + 1, 3):
            kunci.value = amp(pendek, f - 1, s)
            kunci.keyframe_insert("value", frame=f)
        kunci.value = 0.0
        kunci.keyframe_insert("value", frame=b)

# ---------- material & prop (sama still v3) ----------
M = lambda c, k=0.85: K._mat(c, k)
MAT = {
    "kayu": M((0.25, 0.13, 0.05), 0.8), "besi": M((0.18, 0.19, 0.21), 0.4),
    "daun": M((0.04, 0.30, 0.03), 0.7), "daun_muda": M((0.10, 0.45, 0.05), 0.7),
    "tali": M((0.75, 0.70, 0.55), 0.9), "merah": M((0.55, 0.03, 0.02), 0.6),
    "air": M((0.20, 0.27, 0.23), 0.45),
}

class Setup:
    def __init__(self, kunci, pref):
        self.kunci, self.pref = kunci, pref
        self.props, self.cast, self.info = [], {}, {}
    def prop(self, ob):
        self.props.append(ob); return ob
    def box(self, nm, uk, lok, mat, rot=(0, 0, 0)):
        o = K.G.box(self.pref + nm, uk, lok, mat)
        o.rotation_euler = rot; return self.prop(o)
    def cyl(self, nm, r, h, lok, mat, rot=(0, 0, 0)):
        return self.prop(K.G.cyl(self.pref + nm, r, h, lok, mat, rot=rot))
    def bola(self, nm, pusat, rad, mat):
        return self.prop(K.G.bola(self.pref + nm, pusat, rad, mat))
    def kapsul(self, nm, a, b, r, mat, parent=None):
        return self.prop(K.G.kapsul(self.pref + nm, a, b, r, r, mat,
                                    parent=parent))
    def bibit(self, nm, x, y, z, tinggi=0.32, n=7, sebar=0.05, parent=None):
        for i in range(n):
            a = 2 * math.pi * i / n
            ujung = (x + sebar * math.cos(a), y + sebar * math.sin(a),
                     z + tinggi * (0.8 + 0.25 * ((i * 37) % 5) / 4))
            self.kapsul("%s_d%d" % (nm, i), (x, y, z), ujung, 0.008,
                        MAT["daun_muda"] if i % 2 else MAT["daun"],
                        parent=parent)
    def cangkul(self, nm, x, y, z, arah=0.0):
        dx, dy = math.sin(arah), -math.cos(arah)
        self.kapsul(nm + "_gagang", (x, y, z + 0.02),
                    (x + dx * 0.55, y + dy * 0.55, z + 0.95), 0.022,
                    MAT["kayu"])
        self.box(nm + "_mata", (0.20, 0.03, 0.16), (x, y, z + 0.07),
                 MAT["besi"], rot=(math.radians(-25), 0, arah))
    def cangkul_gerak(self, nm, x, y, z, arah=1.8):
        """Cangkul di bawah root kosong di titik mata: bisa berayun
        sefase siklus kerja pemegangnya."""
        root = bpy.data.objects.new(self.pref + nm + "_akar", None)
        sc.collection.objects.link(root)
        root.location = (x, y, z)
        self.prop(root)
        dx, dy = math.sin(arah), -math.cos(arah)
        self.kapsul(nm + "_gagang", (0, 0, 0.02),
                    (dx * 0.55, dy * 0.55, 0.95), 0.022, MAT["kayu"],
                    parent=root)
        mata = K.G.box(self.pref + nm + "_mata", (0.20, 0.03, 0.16),
                       (0, 0, 0.07), MAT["besi"], parent=root)
        mata.rotation_euler = (math.radians(-25), 0, arah)
        self.prop(mata)
        return root
    def ember(self, nm, x, y, z, mat=None):
        self.cyl(nm, 0.16, 0.28, (x, y, z + 0.14), mat or MAT["merah"])
        self.cyl(nm + "_air", 0.145, 0.02, (x, y, z + 0.27), MAT["air"])
    def petak_kosong(self):
        LP.petak_lumpur(self.pref + "petak", -19.5, 1.0, 7.0, 8.0,
                        z=-0.03, props=self.props)
        LP.pematang(self.pref + "pematang_utara", (-23.4, 5.2),
                    (-15.6, 5.2), z_atas=0.17, props=self.props, seed=11)
        LP.pematang(self.pref + "pematang_selatan", (-23.4, -3.2),
                    (-15.6, -3.2), z_atas=0.17, props=self.props, seed=12)
        LP.pematang(self.pref + "pematang_barat", (-23.2, -3.4),
                    (-23.2, 5.4), z_atas=0.17, props=self.props, seed=13)
        LP.pematang(self.pref + "pematang_timur", (-15.8, -3.4),
                    (-15.8, 5.4), z_atas=0.17, props=self.props, seed=14)
    def orang(self, pendek, varian, lok, hadap, kulit, baju=None,
              bawah=None, **info):
        w = {"kulit": kulit}
        if baju: w["baju"] = baju
        if bawah: w["bawah"] = bawah
        rz = math.degrees(math.atan2(hadap[0], -hadap[1]))
        k = K.buat_karakter(self.pref + pendek, varian, lok,
                            rotasi_z=rz, warna=w)
        self.cast[pendek] = k
        self.info[pendek] = info
        if info.get("pegang"):
            K.pegang(k, info["pegang"][0], info["pegang"][1])
        for sisi, kuat in info.get("genggam", {}).items():
            K.genggam(k, sisi, kuat)
        return k

DARMIN = ("pria", "cokelat", (0.05, 0.28, 0.06), (0.10, 0.07, 0.04))
JALI = ("pria", "sawo_matang", (0.55, 0.30, 0.04), (0.05, 0.08, 0.25))
WANITA = ("wanita", "sawo_terang", (0.45, 0.08, 0.30), None)
def _cast(su, pendek, tipe, lok, hadap, **info):
    varian, kulit, baju, bawah = tipe
    return su.orang(pendek, varian, lok, hadap, kulit, baju=baju,
                    bawah=bawah, **info)

TUNJUK_BAWAH = dict(TUNJUK_R, kepala=(15, 0, 0))

def _bangun01(su):
    su.petak_kosong()
    _cast(su, "darmin", DARMIN, (-15.8, -1.2, 0.17), (0.65, -0.75),
          genggam={"R": "buka"})
    _cast(su, "jali", JALI, (-15.7, 0.6, 0.17), (0.65, -0.75))
    su.cangkul("cangkul1", -15.5, -2.0, 0.17, arah=2.6)
    BN.rumpun_bambu(su.pref + "rumpun_bambu", -16.6, 3.4, 0.0, n=7,
                    props=su.props)

def _bangun02(su):
    su.petak_kosong()
    _cast(su, "darmin", DARMIN, (-15.8, -1.0, 0.17), (1, -0.4))
    _cast(su, "jali", JALI, (-15.8, 0.4, 0.17), (1, -0.4))
    _cast(su, "wanita", WANITA, (-15.8, 1.7, 0.17), (1, -0.4))

def _bangun03(su):
    _cast(su, "darmin", DARMIN, (-4.4, -18.9, 0.01), (0.65, -0.75),
          genggam={"R": "buka"})
    su.cangkul("cangkul3", -4.85, -18.4, 0.01, arah=0.5)
    _cast(su, "jali", JALI, (-5.7, -18.0, 0.01), (0.65, -0.75))
    su.ember("ember3", -6.1, -17.6, 0.01)
    _cast(su, "wanita", WANITA, (-3.4, -18.1, 0.01), (0.65, -0.75),
          pegang=("keranjang", "L"))
    # lampu pos ronda emissive (Emissive Bloom selektif, pagi redup)
    su.kapsul("lampu_pos_tangkai", (-4.55, -18.05, 2.9),
              (-4.55, -18.05, 2.52), 0.012, MAT["besi"])
    su.bola("lampu_pos_bohlam", (-4.55, -18.05, 2.45),
            (0.055, 0.055, 0.07), K._mat((1.0, 0.72, 0.35), 0.4, glow=2.5))
    su.orang("anakl", "anak_laki", (-5.2, -19.9, 0.01), (0.65, -0.75),
             "sawo_matang", baju=(0.9, 0.9, 0.88),
             bawah=(0.55, 0.03, 0.02), mode="jalan")
    su.orang("anakp", "anak_perempuan", (-3.9, -20.1, 0.01),
             (0.65, -0.75), "sawo", baju=(0.9, 0.9, 0.88),
             bawah=(0.55, 0.03, 0.02), mode="jalan")

def _bangun04(su):
    su.petak_kosong()
    _cast(su, "darmin", DARMIN, (-15.8, -0.55, 0.17), (0.12, 1),
          angguk=[0, 2])
    _cast(su, "jali", JALI, (-15.8, 0.35, 0.17), (-0.12, -1),
          angguk=[1, 3])

def _bangun05(su):
    LP.pematang(su.pref + "pematang_saluran", (-11.45, -0.5),
                (-11.45, 5.5), z_atas=0.10, lebar=0.72,
                props=su.props, seed=21)
    _cast(su, "darmin", DARMIN, (-11.35, 2.2, 0.10), (1, 0.1),
          mode="kerja", kerja=(34, -62, -28, 22),
          amp=[0.7, 1.0, 0.5, 0.7], fase=0.0)
    tongkat = []
    BN.tongkat_ukur_bambu(su.pref + "bambu_ukur", -10.55, 2.35, -0.05,
                          tinggi=1.25, props=tongkat)
    su.props += tongkat
    su.gerak_prop = [("bob", tongkat, 0.0)]
    BN.rumpun_bambu(su.pref + "rumpun_bambu5", -12.3, 4.35, 0.05, n=7,
                    props=su.props)
    su.box("patok", (0.09, 0.09, 0.55), (-11.05, 3.1, 0.28), MAT["kayu"])
    su.kapsul("tali_patok", (-11.05, 3.1, 0.52), (-10.55, 2.35, 0.95),
              0.008, MAT["tali"])
    _cast(su, "jali", JALI, (-11.45, 3.75, 0.10), (0.8, -0.5))

def _bangun06(su):
    LP.pematang(su.pref + "pematang_saluran", (-11.45, 3.8),
                (-11.45, 8.6), z_atas=0.10, lebar=0.72,
                props=su.props, seed=22)
    LP.gumpalan_lumpur(su.pref + "lumpur_sumbat", -10.0, 6.2, 0.02,
                       r=0.62, props=su.props, seed=31)
    LP.gumpalan_lumpur(su.pref + "lumpur_sumbat2", -10.2, 5.55, 0.0,
                       r=0.58, props=su.props, seed=32)
    for i, (x, y, a) in enumerate(((-10.3, 6.0, 0.6), (-9.8, 6.5, -0.8),
                                   (-10.1, 6.3, 1.4))):
        su.kapsul("ranting%d" % i,
                  (x - 0.5 * math.cos(a), y - 0.5 * math.sin(a), 0.30),
                  (x + 0.5 * math.cos(a), y + 0.5 * math.sin(a), 0.38),
                  0.03, MAT["kayu"])
    _cast(su, "darmin", DARMIN, (-11.45, 4.9, 0.10), (0.85, 0.5),
          genggam={"R": "buka"})
    _cast(su, "jali", JALI, (-11.5, 7.3, 0.10), (0.85, -0.35))
    su.cangkul("cangkul6", -11.05, 6.9, 0.10, arah=2.2)

def _bangun07(su):
    su.petak_kosong()
    for baris in range(3):
        y = -0.5 + baris * 0.55
        su.kapsul("tali_tanam%d" % baris, (-20.6, y, 0.10),
                  (-18.4, y, 0.10), 0.006, MAT["tali"])
        for i in range(9):
            x = -20.5 + i * 0.25
            su.bola("simpul%d_%d" % (baris, i), (x, y, 0.10),
                    (0.018, 0.018, 0.018), MAT["merah"])
            if not (baris == 0 and i >= 6):
                su.bibit("bibit%d_%d" % (baris, i), x, y, -0.03,
                         tinggi=0.30)
    _cast(su, "darmin", DARMIN, (-18.55, -1.05, -0.045), (-0.25, 1),
          mode="kerja", kerja=(52, -68, -22, 26),
          amp=[1.0, 1.0, 0.8, 1.0], fase=0.6,
          genggam={"R": "genggam", "L": "genggam"})
    akar = bpy.data.objects.new(su.pref + "bibit_tangan_akar", None)
    sc.collection.objects.link(akar)
    akar.location = (-18.75, -0.5, -0.03)
    su.prop(akar)
    su.bibit("bibit_tangan", 0, 0, 0, tinggi=0.34, n=8, parent=akar)
    su.gerak_prop = [("tanam", [akar], 0.6)]
    _cast(su, "wanita", WANITA, (-17.0, 0.55, -0.03), (0.35, -1),
          pegang=("keranjang", "L"))

def _baris_padi(su, nm):
    for baris in range(4):
        for i in range(10):
            su.bibit("%s%d_%d" % (nm, baris, i), -21.5 + i * 0.45,
                     -1.6 + baris * 0.5, -0.03, tinggi=0.62, n=9,
                     sebar=0.09)

def _bangun08(su):
    su.petak_kosong()
    _baris_padi(su, "tumbuh")
    _cast(su, "darmin", DARMIN, (-15.8, -2.75, 0.17), (0.65, -0.75),
          genggam={"R": "buka"})
    _cast(su, "jali", JALI, (-15.8, -0.1, 0.17), (0.65, -0.75))
    _cast(su, "wanita", WANITA, (-15.8, 1.0, 0.17), (0.65, -0.75))

def _bangun09(su):
    LP.pematang(su.pref + "pematang_saluran", (-11.45, 7.6),
                (-11.45, 16.6), z_atas=0.10, lebar=0.72,
                props=su.props, seed=23)
    cast9 = [("darmin", DARMIN), ("jali", JALI),
             ("warga3", ("pria", "sawo", (0.08, 0.15, 0.45),
                         (0.10, 0.07, 0.04))),
             ("wanita", WANITA),
             ("warga5", ("pria", "sawo_matang", (0.40, 0.35, 0.05),
                         (0.05, 0.08, 0.25)))]
    su.gerak_prop = []
    for i, (nm, tipe) in enumerate(cast9):
        y = 8.6 + i * 1.7
        if tipe[0] == "wanita":
            _cast(su, nm, tipe, (-11.45, y, 0.10),
                  (1, 0.15 if i % 2 else -0.15), mode="kerja",
                  kerja=(25, -50, -35, 18), amp=[0.8, 1.0, 0.9, 0.7],
                  fase=i * 1.3)
            su.ember("ember9", -11.0, y + 0.45, 0.10, MAT["besi"])
        else:
            _cast(su, nm, tipe, (-11.45, y, 0.10),
                  (1, 0.15 if i % 2 else -0.15), mode="kerja",
                  kerja=(30 + i * 4, -58, -30 - i * 5, 20),
                  amp=[0.8, 1.0, 0.9, 0.7], fase=i * 1.3,
                  genggam={"R": "genggam", "L": "genggam"})
            akar = su.cangkul_gerak("cangkul9_%d" % i, -10.95,
                                    y - 0.35, 0.02, arah=1.8)
            su.gerak_prop.append(("cangkul", [akar], i * 1.3))
    LP.gumpalan_lumpur(su.pref + "lumpur_angkat", -11.05, 10.2, 0.04,
                       r=0.34, props=su.props, seed=33)

def _bangun10(su):
    su.petak_kosong()
    _baris_padi(su, "tutup")
    _cast(su, "darmin", DARMIN, (-15.8, -0.6, 0.17), (0.7, -0.7),
          genggam={"R": "buka"})
    _cast(su, "jali", JALI, (-15.8, 0.9, 0.17), (0.7, -0.7))
    _cast(su, "wanita", WANITA, (-15.8, 2.3, 0.17), (0.7, -0.7))

# kamera per subshot (pos, target, lens); drone = gerak kontinu
ADEGAN = {
 "01": dict(bangun=_bangun01, petak=True, kotak=(-28, -6, -12, 12),
   kamera=[((-10.4, -6.4, 2.6), (-17.2, 0.3, 0.3), 36),
           ((-10.8, -6.0, 2.5), (-16.8, -0.1, 0.5), 36),
           ((-11.5, -5.8, 2.5), (-17.4, 0.7, 0.35), 34),
           ((-11.8, 3.6, 2.3), (-16.0, -0.5, 0.55), 36)],
   sub=[{"darmin": TUNJUK_R, "jali": DIAM},
        {"darmin": TUNJUK_R_TEGAS, "jali": NOLEH_KIRI},
        {"darmin": TUNJUK_BAWAH, "jali": LIHAT_BAWAH},
        {"darmin": NOLEH_KANAN, "jali": KAGET_RINGAN}],
   eks={"darmin": ["netral"] * 3 + ["senyum"],
        "jali": ["kaget", "kaget", "netral", "kaget"]}),
 "02": dict(bangun=_bangun02, petak=True, kotak=(-36, 26, -36, 32),
   drone=((-19.5, -7.5, 2.2), (-27, -14, 12),
          (-16.5, 0.2, 0.3), (-5, 3, 0), 30, 28),
   sub=[{"darmin": DIAM, "jali": DIAM, "wanita": DIAM},
        {"darmin": NOLEH_KIRI, "jali": DIAM, "wanita": DIAM},
        {"darmin": LIHAT_BAWAH, "jali": NOLEH_KANAN, "wanita": DIAM},
        {"darmin": DIAM, "jali": DIAM, "wanita": DIAM}],
   eks={"darmin": ["netral", "netral", "netral", "senyum"],
        "jali": ["senyum"] * 4, "wanita": ["senyum"] * 4}),
 "03": dict(bangun=_bangun03, petak=False, kotak=(-14, 8, -32, -10),
   kamera=[((1.8, -27.0, 2.9), (-4.4, -18.8, 0.55), 34),
           ((-0.4, -25.2, 2.5), (-4.4, -19.1, 0.55), 36),
           ((2.4, -25.8, 2.6), (-4.6, -18.9, 0.4), 32),
           ((0.8, -27.8, 3.2), (-4.6, -18.8, 0.5), 32)],
   sub=[{"darmin": DIAM, "jali": DIAM, "wanita": DIAM},
        {"darmin": TUNJUK_R, "jali": NOLEH_KIRI, "wanita": DIAM},
        {"darmin": TUNJUK_R_TEGAS, "jali": DIAM, "wanita": NOLEH_KANAN},
        {"darmin": DIAM, "jali": DIAM, "wanita": DIAM}],
   eks={"darmin": ["senyum", "netral", "netral", "senyum"],
        "jali": ["senyum"] * 4, "wanita": ["senyum"] * 4,
        "anakl": ["netral", "senyum", "senyum", "senyum"],
        "anakp": ["netral", "senyum", "senyum", "senyum"]}),
 "04": dict(bangun=_bangun04, petak=True, kotak=(-24, -7, -9, 9),
   kamera=[((-11.7, -0.15, 2.0), (-15.8, -0.15, 0.72), 36),
           ((-12.6, -2.2, 1.9), (-15.8, -0.3, 0.7), 38),
           ((-12.6, 1.9, 1.9), (-15.8, 0.1, 0.7), 38),
           ((-10.8, -0.15, 2.3), (-15.8, -0.1, 0.6), 34)],
   sub=[{"darmin": BICARA_GESTUR, "jali": DENGAR},
        {"darmin": DENGAR, "jali": BICARA_GESTUR},
        {"darmin": BICARA_TUNJUK, "jali": DENGAR},
        {"darmin": DENGAR, "jali": BICARA_GESTUR}],
   eks={"darmin": ["netral", "netral", "netral", "senyum"],
        "jali": ["kaget", "netral", "netral", "senyum"]}),
 "05": dict(bangun=_bangun05, petak=False, kotak=(-20, -4, -6, 12),
   kamera=[((-14.6, -1.6, 2.2), (-11.0, 2.8, 0.5), 38),
           ((-13.2, -1.2, 2.0), (-11.1, 2.6, 0.45), 38),
           ((-13.8, -1.4, 2.4), (-11.0, 2.8, 0.65), 36),
           ((-15.6, -1.2, 2.5), (-11.2, 3.0, 0.5), 34)],
   sub=[{"jali": DIAM}, {"jali": LIHAT_BAWAH},
        {"jali": NOLEH_KANAN}, {"jali": DIAM}],
   eks={"darmin": ["netral"] * 4,
        "jali": ["senyum", "netral", "netral", "senyum"]}),
 "06": dict(bangun=_bangun06, petak=False, kotak=(-19, -2, -4, 14),
   kamera=[((-6.8, 0.6, 2.5), (-11.0, 6.1, 0.4), 36),
           ((-7.6, 1.8, 2.2), (-10.9, 5.6, 0.4), 36),
           ((-14.4, 1.6, 2.2), (-11.2, 5.7, 0.5), 36),
           ((-15.2, 0.8, 2.8), (-11.0, 6.2, 0.4), 34)],
   sub=[{"darmin": TUNJUK_R, "jali": DIAM},
        {"darmin": TUNJUK_R_TEGAS, "jali": LIHAT_BAWAH},
        {"darmin": TUNJUK_BAWAH, "jali": NOLEH_KIRI},
        {"darmin": DIAM, "jali": KAGET_RINGAN}],
   eks={"darmin": ["netral"] * 4,
        "jali": ["kaget", "kaget", "netral", "kaget"]}),
 "07": dict(bangun=_bangun07, petak=True, kotak=(-27, -9, -11, 9),
   kamera=[((-14.4, -5.2, 2.2), (-17.7, -0.1, 0.3), 34),
           ((-14.8, -5.2, 2.2), (-18.0, 0.0, 0.35), 36),
           ((-14.6, -5.6, 2.3), (-17.9, 0.1, 0.35), 32),
           ((-13.4, -2.4, 2.5), (-17.7, 0.2, 0.35), 34)],
   sub=[{"wanita": DIAM}, {"wanita": NOLEH_KIRI},
        {"wanita": LIHAT_BAWAH}, {"wanita": DIAM}],
   eks={"darmin": ["netral"] * 4, "wanita": ["senyum"] * 4}),
 "08": dict(bangun=_bangun08, petak=True, kotak=(-28, -5, -14, 10),
   kamera=[((-9.8, -8.2, 3.0), (-17.2, -0.7, 0.35), 34),
           ((-11.0, -7.2, 2.7), (-16.7, -0.6, 0.4), 34),
           ((-11.8, -6.4, 2.4), (-17.0, 0.0, 0.4), 32),
           ((-8.6, -9.6, 3.6), (-17.4, -0.4, 0.3), 32)],
   sub=[{"darmin": TUNJUK_R, "jali": DIAM, "wanita": DIAM},
        {"darmin": TUNJUK_R_TEGAS, "jali": NOLEH_KIRI, "wanita": DIAM},
        {"darmin": TUNJUK_BAWAH, "jali": DIAM, "wanita": NOLEH_KANAN},
        {"darmin": DIAM, "jali": DIAM, "wanita": DIAM}],
   eks={"darmin": ["senyum"] * 4, "jali": ["senyum"] * 4,
        "wanita": ["senyum"] * 4}),
 "09": dict(bangun=_bangun09, petak=False, kotak=(-22, -4, 0, 22),
   kamera=[((-17.0, 0.8, 3.4), (-11.2, 12.0, 0.45), 32),
           ((-16.4, 3.4, 3.2), (-11.3, 11.6, 0.45), 32),
           ((-19.2, 1.2, 4.2), (-11.3, 12.3, 0.45), 28),
           ((-17.5, -0.5, 4.2), (-11.2, 12.0, 0.4), 32)],
   sub=[{}, {}, {}, {}],
   eks={nm: ["netral", "netral", "netral", "senyum"]
        for nm in ("darmin", "jali", "warga3", "wanita", "warga5")}),
 "10": dict(bangun=_bangun10, petak=True, kotak=(-36, 26, -36, 32),
   drone=((-21, -12.5, 6.5), (-30, -20, 19),
          (-15.5, 0.3, 0.3), (-3, 5, 0), 28, 26),
   sub=[{"darmin": TUNJUK_R, "jali": DIAM, "wanita": DIAM},
        {"darmin": TUNJUK_R, "jali": NOLEH_KIRI, "wanita": DIAM},
        {"darmin": DIAM, "jali": DIAM, "wanita": DIAM},
        {"darmin": DIAM, "jali": DIAM, "wanita": DIAM}],
   eks={"darmin": ["senyum"] * 4, "jali": ["senyum"] * 4,
        "wanita": ["senyum"] * 4}),
}

# ---------- bangun + animasikan setup per adegan ----------
SETUPS = {}
def _animasi_setup(su, kunci):
    shots = GRUP[kunci]
    batas = [(s["start_frame"] + 1, s["end_frame"]) for s in shots]
    f_awal, f_akhir = batas[0][0], batas[-1][1]
    spec = ADEGAN[kunci]
    for pendek, k in su.cast.items():
        info = su.info[pendek]
        mode = info.get("mode", "pose")
        fase = info.get("fase", (hash(pendek) % 10) / 3.0)
        if mode == "kerja":
            _kerja(k, f_awal, f_akhir, info["kerja"], info["amp"],
                   batas, fase=fase)
        elif mode == "jalan":
            K.jalan(k, f_awal, 72)  # melangkah nyata +-1,9 m lalu diam
            _transisi(k, f_awal + 73, f_akhir, _pose(k, DIAM),
                      _pose(k, DIAM), fase=fase)
        else:
            prev = None
            for i, s in enumerate(shots):
                target = _pose(k, spec["sub"][s["_sub"]].get(pendek, DIAM))
                if prev is None:
                    prev = K._campur(_pose(k, DIAM), target, 0.55)
                _transisi(k, batas[i][0], batas[i][1], prev, target,
                          fase=fase)
                prev = target
            # anggukan bicara hanya pada shot dialog aktor ini
            for i, s in enumerate(shots):
                if not (s.get("dialog") and s.get("aktor") == pendek):
                    continue
                a, b = batas[i]
                target = _pose(k, spec["sub"][shots[i]["_sub"]]
                               .get(pendek, DIAM))
                f = a + 15
                while f <= b:
                    p = {n: (v if n == "z" else list(v))
                         for n, v in target.items()}
                    g = math.sin(2 * math.pi * (f - a) / 18.0)
                    p["kepala"][0] += math.radians(4.5 * g)
                    p["bahu_R"][0] += math.radians(5.0 * g)
                    K._terapkan(k, p, f)
                    f += 6
        _ekspresi_sub(k, spec["eks"].get(pendek, ["netral"] * 4), batas)
        _mulut(k, pendek, shots)
    for jenis, objs, fase in getattr(su, "gerak_prop", []):
        dasar = {o.name: tuple(o.location) for o in objs}
        f = f_awal
        while f <= f_akhir:
            s = math.sin(2 * math.pi * (f - f_awal) / 36.0 + fase)
            for o in objs:
                bx, by, bz = dasar[o.name]
                if jenis == "bob":       # tongkat ukur naik-turun di air
                    o.location = (bx + 0.008 * s, by, bz + 0.015 * s)
                    o.keyframe_insert("location", frame=f)
                elif jenis == "tanam":   # bibit terangkat lalu ditanam
                    o.location = (bx, by + 0.02 * s,
                                  bz + 0.03 * (0.5 - 0.5 * s))
                    o.keyframe_insert("location", frame=f)
                elif jenis == "cangkul":  # ayun sefase siklus kerja
                    o.rotation_euler = (0, math.radians(-6 * s), 0)
                    o.location = (bx, by, bz + 0.02 * max(0.0, -s))
                    o.keyframe_insert("rotation_euler", frame=f)
                    o.keyframe_insert("location", frame=f)
            f += 6

def bangun(kunci):
    if kunci not in SETUPS:
        su = Setup(kunci, "PD%s_" % kunci)
        ADEGAN[kunci]["bangun"](su)
        _animasi_setup(su, kunci)
        su.objek = [o for o in sc.objects
                    if o.name.startswith(su.pref)]
        n_bump = _bump_bambu([o for o in su.props
                              if "bambu" in o.name.lower()])
        print("SETUP", kunci, "cast", list(su.cast), "objek",
              len(su.objek), "bump_bambu_mat", n_bump, flush=True)
        SETUPS[kunci] = su
    return SETUPS[kunci]

# ---------- visibilitas: koridor per adegan + vegetasi dekat kamera ----------
DUNIA = [(o, o.hide_render) for o in sc.objects
         if not o.name.startswith("PD")]
KEEP_KATA = ("tanah", "gunung", "jalan", "aspal", "marka",
             "air_saluran", "dasar_saluran", "air_sawah", "pematang",
             "sungai", "jembatan")
def _kamera_shot(shot, frame):
    """(pos, target, lens) frame ini: drone kontinu / dolly 4%."""
    spec = ADEGAN[shot["_adegan"]]
    f0 = frame - 1
    if "drone" in spec:
        p0, p1, t0, t1, l0, l1 = spec["drone"]
        grup = GRUP[shot["_adegan"]]
        a, b = grup[0]["start_frame"], grup[-1]["end_frame"] - 1
        u = min(1.0, max(0.0, (f0 - a) / max(1, b - a)))
        u = u * u * u * (u * (u * 6 - 15) + 10)  # smoothstep take-off
        pos = tuple(p0[i] + (p1[i] - p0[i]) * u for i in range(3))
        tgt = tuple(t0[i] + (t1[i] - t0[i]) * u for i in range(3))
        return pos, tgt, l0 + (l1 - l0) * u
    pos, tgt, lens = spec["kamera"][shot["_sub"]]
    u = (f0 - shot["start_frame"]) / max(1, shot["frame_count"] - 1)
    k = min(u / 0.75, 1.0)
    k = k * k * k * (k * (k * 6 - 15) + 10)
    pos = tuple(pos[i] + (tgt[i] - pos[i]) * 0.04 * k for i in range(3))
    return pos, tgt, lens

_terapan = [None]
def _terapkan_visibilitas(shot, frame):
    kunci, sub = shot["_adegan"], shot["_sub"]
    if _terapan[0] == (kunci, sub):
        return
    _terapan[0] = (kunci, sub)
    spec = ADEGAN[kunci]
    xmin, xmax, ymin, ymax = spec["kotak"]
    cam_pos, _, _ = _kamera_shot(shot, shot["start_frame"] + 1)
    for o, awal_sembunyi in DUNIA:
        if o.type != "MESH":
            continue
        if awal_sembunyi:
            o.hide_render = True
            continue
        nama = o.name.lower()
        p = o.matrix_world.translation
        sembunyi = not (xmin <= p.x <= xmax and ymin <= p.y <= ymax) \
            and not any(k in nama for k in KEEP_KATA)
        if spec["petak"] and "padi" in nama \
                and -23.4 < p.x < -15.6 and -3.4 < p.y < 5.4:
            sembunyi = True  # padi lama di petak kosong Darmin
        if kunci == "03" and ("tiang" in nama or "lampu_jalan" in nama) \
                and (p.xy - Vector((-1.5, -22.5))).length < 7:
            sembunyi = True
        if "padi" in nama and (p - Vector(cam_pos)).length < 3.2:
            sembunyi = True  # vegetasi menutup bingkai (pola still)
        if any(k in nama for k in ("pisang", "bambu", "daun", "grass")) \
                and (p.xy - Vector(cam_pos[:2])).length < 4.6:
            sembunyi = True
        o.hide_render = sembunyi
        o.hide_viewport = sembunyi  # raycast audit hormati viewport
    for k2, su in SETUPS.items():
        for o in su.objek:
            if any(k in o.name for k in ("air_mata", "aliran", "tetes")) \
                    and k2 == kunci:
                continue  # ikuti kunci ekspresi
            o.hide_render = k2 != kunci
            o.hide_viewport = k2 != kunci

def siapkan(frame):
    """Frame Blender 1-based -> shot; pose dari keyframe, kamera +
    visibilitas prosedural (hard cut antar subshot)."""
    f0 = frame - 1
    shot = None
    for s in SHOTS_TL:
        if s["start_frame"] <= f0 < s["end_frame"]:
            shot = s
            break
    if shot is None:
        shot = SHOTS_TL[-1]
    bangun(shot["_adegan"])
    sc.frame_set(frame)
    _terapkan_visibilitas(shot, frame)
    pos, tgt, lens = _kamera_shot(shot, frame)
    cam.location = pos
    cam.data.lens = lens
    cam.rotation_euler = (Vector(tgt) - Vector(pos)).to_track_quat(
        "-Z", "Y").to_euler()
    bpy.context.view_layer.update()
    return shot

def render_range(f0, f1, outdir, samples=16, lebar=720):
    os.makedirs(outdir, exist_ok=True)
    sc.cycles.samples = samples
    sc.render.resolution_x = lebar
    sc.render.resolution_y = int(lebar * 16 / 9)
    for f in range(f0, f1 + 1):
        shot = siapkan(f)
        sc.render.filepath = os.path.join(outdir, "f%05d.png" % f)
        bpy.ops.render.render(write_still=True)
        print("FRAME", f, shot["id"], "TL", TL_SRC, "ENV", ENV_SRC,
              flush=True)

def audit():
    for kunci in sorted(GRUP):
        bangun(kunci)
    os.makedirs(os.path.join(BASE, "qa"), exist_ok=True)
    semua, lip, lip_narasi = [], {}, 0
    for s in SHOTS_TL:
        for pendek in ("darmin", "jali"):
            for f in range(s["start_frame"], s["end_frame"]):
                if amp(pendek, f, s) > 0:
                    lip[pendek] = lip.get(pendek, 0) + 1
                    if not s.get("dialog"):
                        lip_narasi += 1
        f = s["start_frame"] + 1 + min(15, s["frame_count"] // 2)
        siapkan(f)
        su = SETUPS[s["_adegan"]]
        temuan = G3.gerbang_shot_v3(
            [su.pref + p for p in su.cast], kamera=cam,
            label=s["id"],
            csv_path=os.path.join(BASE, "qa", "audit_" + s["id"] + ".csv"),
            wajib=False)
        semua += [(s["id"], t) for t in temuan]
    print("AUDIT_RINGKASAN shot=%d total_frame=%d timeline=%s "
          "envelope=%s lip=%s lip_narasi=%d temuan=%d"
          % (len(SHOTS_TL), TOTAL, TL_SRC, ENV_SRC, lip, lip_narasi,
             len(semua)), flush=True)
    for sid, t in semua:
        print("TEMUAN", sid, t, flush=True)
    if semua:
        raise RuntimeError("GERBANG GAGAL %d temuan: %s"
                           % (len(semua), semua[:8]))
    print("AUDIT_LOLOS semua shot temuan 0", flush=True)

args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
if args and args[0] == "render":
    render_range(int(args[1]), int(args[2]), args[3],
                 int(args[4]) if len(args) > 4 else 16,
                 int(args[5]) if len(args) > 5 else 720)
elif args and args[0] == "qa":
    out, samples, lebar = args[1], int(args[2]), int(args[3])
    if os.environ.get("QA_ENGINE") == "WORKBENCH":
        sc.render.engine = "BLENDER_WORKBENCH"
        sh = sc.display.shading
        sh.light = "STUDIO"; sh.color_type = "MATERIAL"
        sh.show_cavity = True
    os.makedirs(out, exist_ok=True)
    sc.cycles.samples = samples
    sc.render.resolution_x = lebar
    sc.render.resolution_y = int(lebar * 16 / 9)
    for a in args[4:]:
        f = int(a); shot = siapkan(f)
        sc.render.filepath = os.path.join(out, "qa%05d.png" % f)
        bpy.ops.render.render(write_still=True)
        print("QA", f, shot["id"], flush=True)
elif args and args[0] == "audit":
    audit()
else:
    print("TOTAL", TOTAL, "SHOT", len(SHOTS_TL), "TIMELINE", TL_SRC,
          "ENVELOPE", ENV_SRC, flush=True)
