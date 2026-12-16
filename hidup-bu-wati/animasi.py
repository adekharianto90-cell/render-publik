#!/usr/bin/env python3
"""Hidup Bu Wati — animasi penuh dari dunia desa-tetap asli + aset tetap.
Memakai ulang build_stills_desa.py (casting/lokasi/pose disetujui pengguna
16 Des) lalu menganimasikan: kamera meluncur + menembus layar HP/TV (cut
tersembunyi di push-in akhir shot layar), karakter bergerak sewajarnya
ekspresif (jalan melangkah, napas, tremor takut, sarapan), bumbu kehidupan
(kunang-kunang malam, burung + daun jatuh siang).
Mode:
  blender -b --python animasi.py -- slim
      -> slim_desa_wati.blend (subset desa, tanpa objek tambah; build
         script menambahkannya tiap render) untuk release GitHub.
  blender -b --python animasi.py -- render START END OUTDIR [samples] [lebar]
      -> frame PNG START..END (24 fps) menurut timeline.json bila ada,
         else estimasi.
Env WATI_BLEND: path blend dasar (default desa_realistis.blend;
di GitHub: slim_desa_wati.blend hasil unduh release).
"""
import json, math, os, sys
import bpy
from mathutils import Vector

BASE = os.path.dirname(os.path.abspath(__file__))
FPS = 24

# --- muat build_stills_desa.py sampai definisi SHOTS (tanpa render still) ---
src = open(os.path.join(BASE, "build_stills_desa.py")).read()
src = src.split("pilih = sys.argv")[0]
blend_dasar = os.environ.get(
    "WATI_BLEND", os.path.expanduser("~/workspace/desa-tetap/desa_realistis.blend"))
src = src.replace(
    'os.path.expanduser("~/workspace/desa-tetap/desa_realistis.blend")',
    repr(blend_dasar))
# karakter_realistis dicari di folder script ini dulu (paket GitHub), lalu desa-tetap
src = src.replace(
    'sys.path.insert(0, os.path.expanduser("~/workspace/desa-tetap"))',
    'sys.path.insert(0, BASE); sys.path.insert(0, os.path.expanduser("~/workspace/desa-tetap"))')
g = {"__file__": os.path.join(BASE, "build_stills_desa.py"), "__name__": "build_wati"}
exec(compile(src, "build_stills_desa.py", "exec"), g)

scene = g["scene"]; wati = g["wati"]; lurah = g["lurah"]; cam = g["cam"]
cam_data = g["cam_data"]; SHOTS = g["SHOTS"]; GRUP = g["GRUP"]
aim = g["aim"]; lengan = g["lengan"]; kamera = g["kamera"]
hp_di_tangan = g["hp_di_tangan"]; set_hp_tex = g["set_hp_tex"]
RX, RY = g["RX"], g["RY"]
mat = g["mat"]; bola = g["bola"]

# ---------- timeline: 18 shot, bobot detik estimasi per beat naskah ----------
BOBOT = {"01_chat_ai": 5.0, "02_grid_nol": 7.0, "03_bangun_kaget": 4.0,
         "04_analytics_10jt": 5.0, "05_video_tidur_hp": 8.0,
         "06_tidur_kamar": 3.0, "07_pegang_kepala": 3.5,
         "08_dapur_jendela": 4.0, "09_lapor_rt": 7.0, "10_pasar": 3.0,
         "11_sawah": 2.5, "12_angkot": 4.0, "13_tutup_saluran": 3.0,
         "14_profil_baru": 5.5, "15_rumah_ujung_desa": 8.0,
         "16_warung_tv_katalog": 9.0, "17_tv_live": 3.5,
         "18_membeku_akhir": 4.0}
LAYAR = {"01_chat_ai", "02_grid_nol", "04_analytics_10jt", "05_video_tidur_hp",
         "13_tutup_saluran", "14_profil_baru", "17_tv_live"}
JALAN = {"10_pasar", "11_sawah", "12_angkot"}
MALAM = {"01_chat_ai", "02_grid_nol", "03_bangun_kaget", "04_analytics_10jt",
         "05_video_tidur_hp", "06_tidur_kamar", "07_pegang_kepala",
         "08_dapur_jendela", "13_tutup_saluran", "14_profil_baru",
         "15_rumah_ujung_desa", "16_warung_tv_katalog", "17_tv_live",
         "18_membeku_akhir"}

def timeline():
    """[(nama, setup, kam, f0, f1)] frame 1-based inklusif."""
    tj = os.path.join(BASE, "timeline.json")
    bobot = dict(BOBOT)
    if os.path.exists(tj):
        bobot.update(json.load(open(tj))["bobot_detik"])
    hasil, f = [], 1
    for nama, setup, kam in SHOTS:
        n = max(12, int(round(bobot[nama] * FPS)))
        hasil.append((nama, setup, kam, f, f + n - 1)); f += n
    return hasil

# ---------- bumbu kehidupan ----------
kunang = [bola("bumbu", f"kunang{i}", (0, -80, 1), (0.016,) * 3,
               mat(f"kunang{i}", (0.9, 0.95, 0.4), emit=(0.85, 0.95, 0.35), emit_str=5))
          for i in range(12)]
daun = [bola("bumbu", f"daun{i}", (0, -80, 2), (0.055, 0.02, 0.075),
             mat(f"daun{i}", (0.25, 0.5, 0.15))) for i in range(8)]
burung = []
for i in range(3):
    b = bola("bumbu", f"burung{i}", (0, -80, 6), (0.16, 0.05, 0.05),
             mat(f"burung{i}", (0.08, 0.08, 0.10)))
    burung.append(b)

def bumbu(nama, t, pusat):
    malam = nama in MALAM
    for i, o in enumerate(kunang):
        o.hide_render = not malam
        if malam:
            o.location = (pusat[0] + math.sin(t * 0.7 + i * 2.1) * (1.2 + i % 3),
                          pusat[1] + math.cos(t * 0.53 + i * 1.7) * (1.2 + i % 4),
                          0.7 + 0.45 * math.sin(t * 1.3 + i))
    for i, o in enumerate(daun):
        o.hide_render = malam
        if not malam:
            jatuh = (t * 0.22 + i * 0.37) % 1.0
            o.location = (pusat[0] + math.sin(t * 1.6 + i * 2.4) * 1.6 + i * 0.4 - 1.4,
                          pusat[1] + math.cos(t * 1.1 + i) * 1.2,
                          2.6 - jatuh * 2.4)
            o.rotation_euler = (t * 2.2 + i, t * 1.7, i)
    for i, o in enumerate(burung):
        o.hide_render = malam
        if not malam:
            x = pusat[0] - 14 + ((t * 2.6 + i * 5.0) % 28)
            o.location = (x, pusat[1] + 6 + i * 1.5,
                          5.5 + i + 0.35 * math.sin(t * 6 + i * 2))
            o.scale = (0.16, 0.05, 0.05 + 0.05 * abs(math.sin(t * 9 + i * 2)))

# ---------- gerak karakter per shot ----------
def gerak(nama, t, u, basis_loc, basis_rotz):
    """t detik dalam shot, u 0..1 progres shot. Pose dasar sudah di-setup."""
    napas = math.sin(t * 2.4) * 0.012
    if nama in JALAN:
        ph = t * 5.2
        s, c = math.sin(ph), math.cos(ph)
        aim(wati, "upperleg01.L", (0.05, -0.55 * s, -0.85))
        aim(wati, "upperleg02.L", (0.05, -0.55 * s, -0.85))
        aim(wati, "lowerleg01.L", (0.03, -0.15 - 0.35 * max(0, -c), -1.0))
        aim(wati, "lowerleg02.L", (0.03, -0.15 - 0.35 * max(0, -c), -1.0))
        aim(wati, "upperleg01.R", (-0.05, 0.55 * s, -0.85))
        aim(wati, "upperleg02.R", (-0.05, 0.55 * s, -0.85))
        aim(wati, "lowerleg01.R", (-0.03, -0.15 - 0.35 * max(0, c), -1.0))
        aim(wati, "lowerleg02.R", (-0.03, -0.15 - 0.35 * max(0, c), -1.0))
        lengan(wati, "L", (0.24, 0.40 * s, -0.90), (0.14, 0.15 * s - 0.1, -0.95))
        lengan(wati, "R", (0.24, -0.40 * s, -0.90), (0.14, -0.15 * s - 0.1, -0.95))
        fwd = Vector((math.sin(basis_rotz), -math.cos(basis_rotz), 0))
        wati.location = Vector(basis_loc) + fwd * (t * 0.55) + Vector((0, 0, abs(c) * 0.025))
        aim(wati, "head", (0, -0.05 + napas, 1.0))
    elif nama == "06_tidur_kamar":
        aim(wati, "spine01", (0, 0.02 * math.sin(t * 1.4), 1.0))
        aim(wati, "head", (0.03 * math.sin(t * 0.7), 0.05, 1.0))
    elif nama == "08_dapur_jendela":
        angkat = 0.5 + 0.5 * math.sin(t * 2.6)
        lengan(wati, "R", (0.38, -0.65, -0.65), (-0.10, -0.55, -0.25 + 0.8 * angkat))
        aim(wati, "head", (0, -0.22 + 0.10 * angkat, 1.0))
        wati.location = Vector(basis_loc) + Vector((0, 0, napas * 0.4))
    elif nama in ("03_bangun_kaget", "07_pegang_kepala", "09_lapor_rt"):
        tremor = math.sin(t * 17) * 0.006
        wati.location = Vector(basis_loc) + Vector((tremor, 0, napas))
        aim(wati, "head", (math.sin(t * 1.8) * 0.06, -0.02, 1.0))
        if nama == "09_lapor_rt":
            aim(lurah, "head", (math.sin(t * 1.2) * 0.08, 0.02, 1.0))
    elif nama in LAYAR or nama in ("15_rumah_ujung_desa",):
        wati.location = Vector(basis_loc) + Vector((0, 0, napas * 0.5))
        aim(wati, "head", (math.sin(t * 0.9) * 0.04, -0.28, 1.0))
    elif nama == "16_warung_tv_katalog":
        # duduk menonton: kepala naik perlahan, badan membeku di akhir
        kaku = min(1.0, u * 1.6)
        aim(wati, "head", (0, -0.05 + 0.27 * kaku, 1.0))
        wati.location = Vector(basis_loc) + Vector((0, 0, napas * (1 - kaku)))
    elif nama == "18_membeku_akhir":
        wati.location = Vector(basis_loc) + Vector((math.sin(t * 23) * 0.0025, 0, 0))
        aim(wati, "head", (0, 0.10, 1.0))
    else:
        wati.location = Vector(basis_loc) + Vector((0, 0, napas))

def kamera_anim(nama, u, pos_akhir, target, lens):
    """Meluncur masuk (slide cepat lalu hold ala Bebek); shot layar
    push-in menembus layar di 22% akhir (cut tersembunyi)."""
    pos_akhir, target = Vector(pos_akhir), Vector(target)
    arah = (target - pos_akhir); jarak = arah.length; arah.normalize()
    if nama in LAYAR:
        if u < 0.72:
            e = 1 - (1 - u / 0.72) ** 3
            pos = pos_akhir - arah * (0.55 * (1 - e)) + Vector((0.18 * (1 - e), 0, 0.10 * (1 - e)))
        else:
            v = (u - 0.72) / 0.28; e = v * v
            pos = pos_akhir + arah * (jarak * 0.92 * e)
        kamera(tuple(pos), tuple(target), lens)
    elif nama == "18_membeku_akhir":
        e = 1 - (1 - min(1, u * 1.4)) ** 3
        pos = pos_akhir - arah * (0.9 * (1 - e))
        kamera(tuple(pos), tuple(target), lens)
    else:
        e = 1 - (1 - min(1, u * 1.5)) ** 3
        sisi = Vector((-arah.y, arah.x, 0)) * (0.45 * (1 - e))
        pos = pos_akhir - arah * (0.85 * (1 - e)) + sisi + Vector((0, 0, 0.22 * (1 - e)))
        kamera(tuple(pos), tuple(target), lens)

# ---------- mode slim ----------
PUSAT = [(RX, RY), (11.5, 26), (-4.5, -8), (-14, 2), (1.5, -17), (6, 29), (4.5, -4)]
def slim():
    lain = g["PENDUDUK_LAIN"]
    for o in list(bpy.data.objects):
        if o.name.startswith("tambah_") or o.name in ("KameraWati",):
            bpy.data.objects.remove(o, do_unlink=True); continue
        if o.name.startswith(lain):
            bpy.data.objects.remove(o, do_unlink=True); continue
        if o.name.startswith(("wati_", "lurah_")):
            continue
        if "gunung" in o.name:
            continue
        d2 = min((o.location.x - px) ** 2 + (o.location.y - py) ** 2 for px, py in PUSAT)
        if d2 > 40 ** 2:
            bpy.data.objects.remove(o, do_unlink=True)
    for img in bpy.data.images:
        if img.size[0] > 512 or img.size[1] > 512:
            img.scale(min(512, img.size[0]), min(512, img.size[1]))
    # mesh raksasa (jakaranda remesh 1,5jt poly) -> decimate agar blend
    # ringan diunduh tiap runner + render tidak berat; bentuk pohon tetap.
    for mesh in list(bpy.data.meshes):
        if len(mesh.polygons) <= 40000 or mesh.name.startswith(("base", "realCap")):
            continue
        salinan = mesh.copy()
        tmp = bpy.data.objects.new("tmp_decimate", salinan)
        scene.collection.objects.link(tmp)
        mod = tmp.modifiers.new("ramping", "DECIMATE")
        mod.ratio = max(0.05, 40000 / len(mesh.polygons))
        bpy.context.view_layer.objects.active = tmp
        try:
            bpy.ops.object.modifier_apply(modifier=mod.name)
            for o in bpy.data.objects:
                if o.type == "MESH" and o.data == mesh:
                    o.data = salinan
            print("DECIMATE", mesh.name, len(salinan.polygons), flush=True)
        except Exception as e:
            print("DECIMATE_GAGAL", mesh.name, e, flush=True)
        bpy.data.objects.remove(tmp, do_unlink=True)
    bpy.ops.outliner.orphans_purge(do_local_ids=True, do_linked_ids=True,
                                   do_recursive=True)
    bpy.ops.file.pack_all()
    tujuan = os.path.join(BASE, "slim_desa_wati.blend")
    bpy.ops.wm.save_as_mainfile(filepath=tujuan, compress=True)
    print("SLIM", tujuan, os.path.getsize(tujuan), "objek", len(bpy.data.objects),
          "gambar", len(bpy.data.images), flush=True)

# ---------- mode render ----------
def render(f0, f1, outdir, samples=16, lebar=720):
    scene.cycles.samples = samples
    scene.render.resolution_x, scene.render.resolution_y = lebar, int(lebar * 16 / 9)
    scene.render.fps = FPS
    os.makedirs(outdir, exist_ok=True)
    tl = timeline()
    total = tl[-1][4]
    print("TOTAL_FRAME", total, flush=True)
    aktif = None; basis_loc = basis_rotz = pos_akhir = target = None; lens = 42
    for f in range(f0, min(f1, total) + 1):
        nama, setup, kam, s0, s1 = next(x for x in tl if x[3] <= f <= x[4])
        if nama != aktif:
            aktif = nama; setup(); kam()
            basis_loc = tuple(wati.location); basis_rotz = wati.rotation_euler.z
            pos_akhir = tuple(cam.location)
            # target kamera: titik 3m di depan kamera akhir
            bpy.context.view_layer.update()
            fwd = cam.matrix_world.to_3x3() @ Vector((0, 0, -1))
            target = tuple(Vector(pos_akhir) + fwd * 3.0)
            lens = cam_data.lens
            if nama in ("03_bangun_kaget",):
                target = (RX + 0.80, RY + 0.50, 0.75)
            print("SHOT", nama, s0, s1, flush=True)
        u = (f - s0) / max(1, (s1 - s0)); t = (f - s0) / FPS
        gerak(nama, t, u, basis_loc, basis_rotz)
        if nama == "03_bangun_kaget":
            hp_di_tangan("L", -0.35)
        elif nama == "07_pegang_kepala":
            hp_di_tangan("L", -0.4)
        elif nama == "15_rumah_ujung_desa":
            hp_di_tangan("R", -0.25)
        pusat = (basis_loc[0], basis_loc[1])
        bumbu(nama, t + s0 / FPS, pusat)
        kamera_anim(nama, u, pos_akhir, target, lens)
        scene.frame_set(f)
        scene.render.filepath = os.path.join(outdir, f"f{f:05d}.png")
        bpy.ops.render.render(write_still=True)
        print("FRAME", f, nama, flush=True)

args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
if args and args[0] == "slim":
    slim()
elif args and args[0] == "render":
    render(int(args[1]), int(args[2]), args[3],
           int(args[4]) if len(args) > 4 else 16,
           int(args[5]) if len(args) > 5 else 720)
elif args and args[0] == "total":
    print("TOTAL_FRAME", timeline()[-1][4])
print("ANIMASI_SELESAI")
