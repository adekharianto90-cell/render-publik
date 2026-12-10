# karakter_perumahan.py v2 — 10 Des 2026
# KARAKTER 2.5D dunia komplek perumahan Blok C (Pak Yusuf dkk).
# Resep: fungsi char_2d / char_desa / disc2d / box2d / flat DISALIN VERBATIM
# dari ~/workspace/desa-tetap/desa_world.py (baris 1149-1360).
# SATU KOREKSI TERBUKTI (lihat bawah): rotasi lengan.
#
# KOREKSI LENGAN (10 Des, dibuktikan uji A/B /tmp/test_arm.py):
#   arm2d verbatim memakai rot_z = atan2(dz, dx). Untuk pose 'tegak',
#   d = (0.02, 0, -0.40) -> rot_z = -87 derajat. Rotasi sumbu Z hanya
#   memutar batang di bidang X-Y, sehingga batang 0,43 m MENGARAH KE
#   KAMERA (foreshortened) — di render, karakter tampak TANPA LENGAN,
#   hanya dua titik tangan melayang di sisi badan (kiri, /tmp/test_arm.png).
#   Padahal referensi-karakter.png (desain resmi yang disetujui) menunjukkan
#   lengan MENGGANTUNG VERTIKAL di sisi badan + tangan bulat di ujungnya.
#   Perbaikan: rotasi sumbu Y, ang_y = atan2(-dz, dx), agar batang sejajar
#   p1->p2 di bidang X-Z. Uji A/B membuktikan kanan (/tmp/test_arm.png)
#   identik dengan referensi. Pose 'tunjuk' (d murni sumbu X) tidak berubah.
#   Baris rot_z asli dipertahankan sebagai komentar di bawah.
# KOREKSI WARNA LENGAN: lengan_m desa di-hardcode hijau gelap (0.08,0.30,0.08)
#   karena semua badan desa hijau. Di sini lengan = badan * 0,55 (bayangan
#   badan) — untuk badan hijau desa hasilnya (0.08,0.25,0.08) ~ sama.
# KULIT: memakai konstanta desa KULIT verbatim (pucat). Bila pengguna mau
#   kulit cokelat seperti video referensi, ubah KULIT di bawah.
#
# File ini TIDAK mengubah dunia_perumahan.py. Dunia dibangun dengan exec
# (mode dunia "interior"/"exterior" lewat sys.argv, seperti v1).
# Objek dunia yang posisinya BUG (jok sepeda + lampu motor memakai koordinat
# absolut, melayang di tengah jalan) DISEMBUNYIKAN di sini (hide_render) —
# hanya bila posisinya cocok dengan koordinat bug; bila pembangun dunia
# sudah memperbaikinya, objek tidak disembunyikan. Perbaikan permanen
# tetap milik pembangun dunia di dunia_perumahan.py.
#
# Pakai: blender -b --python karakter_perumahan.py --render-output <still>
#        --render-format PNG --render-frame 1 -- <mode>
# mode: karakter_interior | karakter_eksterior | karakter_lastri
import bpy
import math
import mathutils
import os
import sys
import time

T_KAR = time.time()
argv = sys.argv
K_MODE = "karakter_interior"
if "--" in argv:
    i = argv.index("--")
    if i + 1 < len(argv):
        K_MODE = argv[i + 1]

# ================= 1. BANGUN DUNIA (jangan edit file dunia) =================
# Dunia butuh mode lewat sys.argv ("interior"/"exterior").
WORLD_MODE = {"karakter_interior": "interior",
              "karakter_eksterior": "exterior",
              "karakter_lastri": "exterior"}[K_MODE]
_saved_argv = sys.argv
sys.argv = ["blender", "--", WORLD_MODE]
# Dunia dimuat dari file di sebelah skrip ini (jalan lokal maupun di repo).
_WORLD_PY = os.path.join(os.path.dirname(os.path.abspath(__file__)),
                         "dunia_perumahan.py")
with open(_WORLD_PY) as _f:
    exec(compile(_f.read(), "dunia_perumahan.py", "exec"), globals())
sys.argv = _saved_argv

# ================= 2. SEMBUNYIKAN OBJEK DUNIA YANG BUG POSISINYA ============
# Jok sepeda: dibuat di (x, 0.3, 0.68) absolut, padahal sepeda di y=+/-4.85
# -> jok melayang di tengah jalan (lempengan gelap aneh di still eksterior).
# Lampu motor: dibuat di (x, -0.78, 0.62) absolut, padahal motor di y=+/-4.6
# -> bola kuning melayang di aspal (dua titik kuning di still eksterior).
_BUG = [("sepeda_hijau_jok", 0.30), ("sepeda_biru_jok", 0.30),
        ("motor_merah_lampu", -0.78), ("motor_biru_lampu", -0.78),
        ("motor_hitam_lampu", -0.78), ("motor_silver_lampu", -0.78)]
for _nm, _ybug in _BUG:
    _o = bpy.data.objects.get(_nm)
    if _o is None:
        print("[KARAKTER] objek bug tidak ada di mode ini:", _nm)
        continue
    _loc = _o.matrix_world.translation
    if abs(_loc.y - _ybug) < 0.05:
        _o.hide_render = True
        print("[KARAKTER] sembunyikan objek bug %s di (%.2f, %.2f, %.2f)"
              % (_nm, _loc.x, _loc.y, _loc.z))
    else:
        print("[KARAKTER] %s sudah di posisi benar (y=%.2f), tidak disembunyikan"
              % (_nm, _loc.y))

# ================= 3. FUNGSI KARAKTER (verbatim desa, kecuali lengan) ======
def flat(name, color, rough=0.8, alpha=1.0):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    b = m.node_tree.nodes.get("Principled BSDF")
    b.inputs["Base Color"].default_value = (*color, 1)
    b.inputs["Roughness"].default_value = rough
    b.inputs["Alpha"].default_value = alpha
    if alpha < 1.0:
        m.blend_method = 'BLEND'
    return m


KULIT = (0.98, 0.84, 0.68)
RAMBUT_HITAM = (0.05, 0.05, 0.05)
GELAP_NAVY = (0.07, 0.09, 0.16)
HITAM = (0.02, 0.02, 0.02)
HITAM_M = flat("hitam_outline", HITAM, 0.7)


def _ikat(obj, parent):
    obj.parent = parent
    obj.matrix_parent_inverse = parent.matrix_world.inverted()
    return obj


def disc2d(parent, loc, w, h, thick, m, name):
    bpy.ops.mesh.primitive_cylinder_add(vertices=32, radius=1, depth=1,
                                        rotation=(math.radians(90), 0, 0),
                                        location=loc)
    o = bpy.context.object
    o.name = name
    o.scale = (w / 2, h / 2, thick)
    o.data.materials.append(m)
    if parent is not None:
        _ikat(o, parent)
    return o


def box2d(parent, loc, w, h, thick, m, name, rot_z=0.0):
    bpy.ops.mesh.primitive_cube_add(location=loc, rotation=(0, 0, rot_z))
    o = bpy.context.object
    o.name = name
    o.scale = (w / 2, thick / 2, h / 2)
    o.data.materials.append(m)
    if parent is not None:
        _ikat(o, parent)
    return o


def box2d_y(parent, loc, w, h, thick, m, name, rot_y=0.0):
    """box2d dengan rotasi sumbu Y (batang di bidang X-Z). Dipakai arm2d."""
    bpy.ops.mesh.primitive_cube_add(location=loc, rotation=(0, rot_y, 0))
    o = bpy.context.object
    o.name = name
    o.scale = (w / 2, thick / 2, h / 2)
    o.data.materials.append(m)
    if parent is not None:
        _ikat(o, parent)
    return o


def arm2d(torso, hip, p1, p2, m, name):
    """Lengan 2.5D. KOREKSI rotasi (lihat header): rotasi sumbu Y agar
    batang sejajar p1->p2 di bidang X-Z (lengan menggantung vertikal).
    Verbatim desa memakai rot_z=atan2(d.z, d.x) -> batang mengarah ke kamera.
    # VERBATIM (salah untuk 'tegak'): ang = math.atan2(d.z, d.x)
    #   box2d(..., rot_z=ang)"""
    p1 = mathutils.Vector(p1)
    p2 = mathutils.Vector(p2)
    d = p2 - p1
    L = d.length
    mid = (p1 + p2) / 2
    ang_y = math.atan2(-d.z, d.x)
    box2d_y(torso, (hip.x + mid.x, hip.y + mid.y + 0.014, hip.z + mid.z),
            L + 0.03, 0.062, 0.02, HITAM_M, name + "_outline", rot_y=ang_y)
    box2d_y(torso, (hip.x + mid.x, hip.y + mid.y, hip.z + mid.z),
            L, 0.034, 0.03, m, name, rot_y=ang_y)
    # Tangan: bulatan gelap di ujung lengan (referensi-karakter).
    disc2d(torso, (hip.x + p2.x, hip.y + p2.y - 0.01, hip.z + p2.z),
           0.07, 0.07, 0.02, HITAM_M, name + "_tangan")


def char_2d(x, y, z0, lean_deg, pose, body_color, head_top, name, batu=False,
            top_color=None):
    """Karakter datar 2.5D ala Radio. lean_deg = miring ke arah +X (derajat).
    pose = 'bungkuk' | 'tunjuk' | 'silang' | 'tegak'. Kaki tetap vertikal.
    batu=True: batu kecil di tangan (untuk pose membungkuk).
    head_top = 'rambut' | 'topi' | 'caping' | 'jilbab' | 'peci'.
    top_color = warna jilbab (None = ungu default).
    Desain RESMI (dikonfirmasi Yang Mulia 9 Des 04:29 WIB, lihat
    referensi-karakter.png): caping ORANYE lebar, kepala bulat besar
    warna kulit, mata titik + alis + senyum kecil, baju hijau berkancing
    (badan TELUR), lengan hijau gelap + tangan bulat, kaki cokelat +
    telapak, outline hitam tebal.
    Proporsi: kepala 0,46 m (30% dari tinggi total 1,53 m), badan
    0,42 x 0,51 m (TELUR — badan bulat 0,42x0,44 terbaca lollipop)."""
    kulit_m = flat("kulit_" + name, KULIT, 0.6)
    badan_m = flat("badan_" + name, body_color, 0.7)
    gelap_m = flat("gelap_" + name, GELAP_NAVY, 0.8)
    # Lengan = bayangan badan (desa: badan hijau -> lengan hijau gelap).
    lengan_m = flat("lengan_" + name,
                   (body_color[0] * 0.55, body_color[1] * 0.55,
                    body_color[2] * 0.55), 0.8)
    kaki_m = flat("kaki_" + name, (0.35, 0.20, 0.10), 0.8)
    rambut_abu_m = flat("rambut_abu_" + name, (0.45, 0.45, 0.48), 0.7)
    topi_m = flat("topi_" + name, (0.08, 0.45, 0.18), 0.7)
    caping_m = flat("caping_" + name, (0.95, 0.55, 0.05), 0.7)

    hip = mathutils.Vector((x, y, z0 + 0.55))
    bpy.ops.object.empty_add(location=hip)
    torso = bpy.context.object
    torso.name = name + "_torso"
    bpy.context.view_layer.update()

    YF = -0.028
    YO = 0.018

    def D(w, h, m, nm, dx=0.0, dy=0.0, dz=0.0, thick=0.035):
        return disc2d(torso, (hip.x + dx, hip.y + dy, hip.z + dz),
                      w, h, thick, m, nm)

    def B(w, h, m, nm, dx=0.0, dy=0.0, dz=0.0, thick=0.03, rot_z=0.0):
        return box2d(torso, (hip.x + dx, hip.y + dy, hip.z + dz),
                     w, h, thick, m, nm, rot_z=rot_z)

    for sx in (-0.09, 0.09):
        box2d(None, (x + sx, y + 0.014, z0 + 0.275), 0.06, 0.55, 0.02,
              HITAM_M, name + "_kaki_outline")
        box2d(None, (x + sx, y, z0 + 0.275), 0.034, 0.55, 0.03,
              kaki_m, name + "_kaki")
        # Telapak kaki: garis pendek mendatar ke luar (referensi-karakter).
        _fs = 1 if sx > 0 else -1
        box2d(None, (x + sx + 0.035 * _fs, y + 0.014, z0 + 0.015),
              0.10, 0.03, 0.02, HITAM_M, name + "_telapak_outline")
        box2d(None, (x + sx + 0.035 * _fs, y, z0 + 0.015),
              0.08, 0.03, 0.03, kaki_m, name + "_telapak")

    D(0.47, 0.56, HITAM_M, name + "_badan_outline", dy=YO, dz=0.26)
    D(0.42, 0.51, badan_m, name + "_badan", dz=0.26)
    for dz in (0.44, 0.31, 0.18, 0.05):
        D(0.032, 0.032, HITAM_M, name + "_kancing", dy=YF, dz=dz, thick=0.012)

    D(0.51, 0.51, HITAM_M, name + "_kepala_outline", dy=YO, dz=0.75)
    D(0.46, 0.46, kulit_m, name + "_kepala", dz=0.75)
    for sgn in (-1, 1):
        D(0.04, 0.055, HITAM_M, name + "_mata", dx=0.085 * sgn, dy=YF, dz=0.78)
        B(0.06, 0.012, HITAM_M, name + "_alis", dx=0.085 * sgn, dy=YF,
          dz=0.86, rot_z=-0.15 * sgn)
    B(0.026, 0.010, HITAM_M, name + "_mulut_kiri", dx=-0.034, dy=YF, dz=0.68, rot_z=-0.5)
    B(0.026, 0.010, HITAM_M, name + "_mulut_tengah", dx=0.0, dy=YF, dz=0.674)
    B(0.026, 0.010, HITAM_M, name + "_mulut_kanan", dx=0.034, dy=YF, dz=0.68, rot_z=0.5)

    if head_top == 'rambut':
        D(0.48, 0.48, HITAM_M, name + "_rambut", dy=0.012, dz=0.82)
    elif head_top == 'topi':
        D(0.52, 0.52, HITAM_M, name + "_topi_outline", dy=0.012, dz=0.82)
        D(0.48, 0.48, topi_m, name + "_topi", dy=0.004, dz=0.82)
        B(0.18, 0.04, topi_m, name + "_topi_lidah", dx=0.20, dy=-0.01, dz=0.84, rot_z=-0.12)
    elif head_top == 'jilbab':
        # Jilbab (Bu Sari): kerudung membingkai wajah + menjuntai ke bahu.
        _jc = top_color if top_color is not None else (0.50, 0.30, 0.60)
        jilbab_m = flat("jilbab_" + name, _jc, 0.7)
        D(0.60, 0.64, HITAM_M, name + "_jilbab_outline", dy=0.030, dz=0.72)
        D(0.56, 0.60, jilbab_m, name + "_jilbab", dy=0.022, dz=0.72)
    elif head_top == 'peci':
        # Peci (Darto): kopiah hitam tanpa lidah di atas kepala — lebih
        # lebar dari kepala (0,52 m) supaya terbaca sebagai topi, bukan
        # tersembunyi di dalam kepala.
        peci_m = flat("peci_" + name, (0.05, 0.05, 0.05), 0.7)
        D(0.52, 0.26, HITAM_M, name + "_peci_outline", dy=0.012, dz=0.93)
        D(0.48, 0.22, peci_m, name + "_peci", dy=0.004, dz=0.93)
    elif head_top == 'caping':
        # Rambut abu di dahi di bawah caping (referensi-karakter) + caping
        # ORANYE lebar (diameter 0,90 m ~ 2x lebar kepala, seperti gambar).
        D(0.38, 0.12, rambut_abu_m, name + "_rambut_abu", dy=-0.020, dz=0.86)
        for (rr, dd, mm, dy) in ((0.48, 0.22, HITAM_M, 0.016), (0.45, 0.20, caping_m, 0.0)):
            bpy.ops.mesh.primitive_cone_add(vertices=24, radius1=rr, radius2=0.02,
                                            depth=dd,
                                            location=(hip.x, hip.y + dy, hip.z + 0.97))
            o = bpy.context.object
            o.name = name + "_caping"
            o.scale = (1.0, 0.15, 1.0)
            o.data.materials.append(mm)
            _ikat(o, torso)

    if pose == 'bungkuk':
        arm2d(torso, hip, (0.13, 0, 0.42), (0.40, 0, -0.35), lengan_m, name + "_lengan_kanan")
        arm2d(torso, hip, (-0.19, 0, 0.42), (-0.22, 0, 0.02), lengan_m, name + "_lengan_kiri")
        if batu:
            batu_m = flat("batu_" + name, (0.35, 0.35, 0.33), 0.9)
            D(0.13, 0.13, batu_m, name + "_batu_tangan", dx=0.40, dy=-0.01, dz=-0.35, thick=0.02)
    elif pose == 'tunjuk':
        arm2d(torso, hip, (-0.20, 0, 0.42), (-0.55, 0, 0.42), lengan_m, name + "_lengan_kanan")
        arm2d(torso, hip, (0.19, 0, 0.42), (0.21, 0, 0.02), lengan_m, name + "_lengan_kiri")
    elif pose == 'silang':
        arm2d(torso, hip, (0.20, -0.032, 0.42), (-0.13, -0.032, 0.26), lengan_m, name + "_lengan_kanan")
        arm2d(torso, hip, (-0.20, -0.032, 0.42), (0.13, -0.032, 0.24), lengan_m, name + "_lengan_kiri")
    else:
        arm2d(torso, hip, (0.19, 0, 0.42), (0.21, 0, 0.02), lengan_m, name + "_lengan_kanan")
        arm2d(torso, hip, (-0.19, 0, 0.42), (-0.21, 0, 0.02), lengan_m, name + "_lengan_kiri")

    torso.rotation_euler = (0, math.radians(lean_deg), 0)
    return torso


def char_desa(x, y, z0, lean_deg, pose, body_color, head_top, name,
             rot_z_deg=0.0, scale=1.0, batu=False, top_color=None):
    """char_2d + arah hadap + skala (anak-anak 0.65). Semua bagian karakter
    dipindah ke satu empty poros di tanah supaya putaran/skala tidak
    mengangkat kaki dari tanah.
    Perbaikan 9 Des ~02:00 WIB (perintah Yang Mulia): karakter WAJIB
    menghadap kamera tiap shot — rot_z tetap TIDAK dipakai lagi. Sebagai
    gantinya base diberi constraint TRACK_TO ke objek kamera: wajah (-Y)
    selalu menghadap kamera yang sedang aktif, jadi tidak ada lagi
    siluet hitam dari belakang di still mana pun."""
    torso = char_2d(x, y, z0, lean_deg, pose, body_color, head_top, name,
                    batu, top_color)
    bpy.ops.object.empty_add(location=(x, y, z0))
    base = bpy.context.object
    base.name = name + "_base"
    bpy.context.view_layer.update()
    inv = base.matrix_world.inverted()
    for o in [oo for oo in bpy.data.objects if oo.name.startswith(name + "_")]:
        if o is base:
            continue
        o.parent = base
        o.matrix_parent_inverse = inv
    base.rotation_euler = (0, 0, math.radians(rot_z_deg))
    base.scale = (scale, scale, scale)
    c = base.constraints.new('TRACK_TO')
    c.target = cam
    c.track_axis = 'TRACK_NEGATIVE_Y'
    c.up_axis = 'UP_Z'
    bpy.context.view_layer.update()
    return base


# ================= 4. KAMERA KARAKTER (SEBELUM char_desa) ==================
scene = bpy.context.scene
scene.render.resolution_x = 720
scene.render.resolution_y = 1280
scene.render.image_settings.file_format = 'PNG'
scene.cycles.samples = 16

cam_data = bpy.data.cameras.new("KameraKarakter")
cam = bpy.data.objects.new("KameraKarakter", cam_data)
bpy.context.collection.objects.link(cam)
scene.camera = cam
target = bpy.data.objects.new("TargetKarakter", None)
bpy.context.collection.objects.link(target)
tc = cam.constraints.new('TRACK_TO')
tc.target = target
tc.track_axis = 'TRACK_NEGATIVE_Z'
tc.up_axis = 'UP_Y'

if K_MODE == "karakter_interior":
    # Interior ruang tamu: kamera induk v2, ronde 2 (10 Des) — kamera
    # dimajukan y=-5 -> -4 supaya sinar bawah mengenai lantai ruangan
    # (bukan rumput luar); dinding memenuhi frame, tanpa langit/rumput.
    cam.location = (-37.0, -4.0, 1.6)
    target.location = (-37.0, 2.0, 0.6)
    cam.data.lens = 20
elif K_MODE == "karakter_eksterior":
    cam.location = (-13.0, 0, 1.7)
    target.location = (-8.0, 0, 1.95)
    cam.data.lens = 28
elif K_MODE == "karakter_lastri":
    cam.location = (-8.0, -4.0, 1.8)
    target.location = (-8.0, 3.0, 1.1)
    cam.data.lens = 30
else:
    raise ValueError("mode tidak dikenal: " + K_MODE)

# ================= 5. AKSESORI KHAS PERUMAHAN ===============================
KUNING_PELUIT = flat("kuning_peluit", (0.95, 0.75, 0.05), 0.6)
ABU_TUA = flat("abu_tua_aksesori", (0.45, 0.45, 0.48), 0.7)

# PENTING (ronde 2, 10 Des): aksesori dipasang sebagai anak TORSO dengan
# koordinat LOKAL torso (hip = 0,0,0; X kiri/kanan, Y depan/belakang,
# Z atas) — menempel persis seperti mata/kancing di char_2d. Alasannya:
# base punya constraint TRACK_TO (miring mengikuti kamera) sehingga posisi
# dunia kepala/badan bergeser dari (x,y,z0); aksesori yang dipasang di
# koordinat dunia + parent ke base jadi tidak sejajar (bukti v2: uban RT
# jatuh di tengah dahi, tali peluit jadi garis vertikal dari mulut;
# lihat /tmp/diag_v2.py — kepala di X -7.79 padahal karakter di X -8.2).
def _disc_torso(nama, dx, dy, dz, w, h, thick, m, nm):
    """Cakram datar di koordinat lokal torso."""
    torso = bpy.data.objects[nama + "_torso"]
    bpy.ops.mesh.primitive_cylinder_add(vertices=32, radius=1, depth=1,
                                        rotation=(0, 0, 0), location=(0, 0, 0))
    o = bpy.context.object
    o.name = nama + "_" + nm
    o.parent = torso
    o.matrix_parent_inverse = mathutils.Matrix.Identity(4)
    o.location = (dx, dy, dz)
    o.rotation_euler = (math.radians(90), 0, 0)
    o.scale = (w / 2, h / 2, thick)
    o.data.materials.append(m)
    return o


def _box_torso(nama, dx, dy, dz, w, h, thick, m, nm, rot_y=0.0):
    """Kotak datar di koordinat lokal torso."""
    torso = bpy.data.objects[nama + "_torso"]
    bpy.ops.mesh.primitive_cube_add(location=(0, 0, 0), rotation=(0, 0, 0))
    o = bpy.context.object
    o.name = nama + "_" + nm
    o.parent = torso
    o.matrix_parent_inverse = mathutils.Matrix.Identity(4)
    o.location = (dx, dy, dz)
    o.rotation_euler = (0, rot_y, 0)
    o.scale = (w / 2, thick / 2, h / 2)
    o.data.materials.append(m)
    return o


def tambah_peluit(nama):
    """Peluit kuning di dada Pak Yusuf + tali hitam bentuk V dari leher.
    (v2: torus diganti V — torus bidang X-Z tampak sebagai garis vertikal
    dari mulut bila dilihat dari depan.)"""
    _box_torso(nama, 0, -0.055, 0.44, 0.05, 0.07, 0.03, KUNING_PELUIT, "peluit")
    _box_torso(nama, 0, -0.04, 0.44, 0.064, 0.084, 0.024, HITAM_M, "peluit_outline")
    # Tali V: dari sisi leher (+/-0.09, dz 0.55) ke peluit (0, dz 0.48).
    for sgn in (-1, 1):
        _box_torso(nama, 0.045 * sgn, -0.0425, 0.515, 0.117, 0.012, 0.015,
                   HITAM_M, "tali", rot_y=math.radians(38 if sgn < 0 else 142))


def tambah_uban(nama):
    """Rambut uban di sisi kepala Pak RT (di bawah peci)."""
    for sgn in (-1, 1):
        _disc_torso(nama, 0.18 * sgn, -0.02, 0.80, 0.08, 0.10, 0.02,
                    ABU_TUA, "uban")


def tambah_pola_batik(nama, warna=None):
    """Pola batik: titik-titik gelap di badan (menghindari 4 kancing di dx=0)."""
    m = warna if warna is not None else HITAM_M
    for (dx, dz) in ((-0.12, 0.38), (0.12, 0.38), (-0.12, 0.25), (0.12, 0.25),
                     (-0.12, 0.12), (0.12, 0.12)):
        _disc_torso(nama, dx, -0.030, dz, 0.036, 0.036, 0.010, m, "pola")


def tambah_motif_daster(nama):
    """Motif lingkaran daster Istri (krem, di sisi badan)."""
    motif_m = flat("motif_daster_" + nama, (0.95, 0.80, 0.55), 0.7)
    for (dx, dz) in ((-0.13, 0.38), (0.13, 0.38), (-0.13, 0.12), (0.13, 0.12)):
        _disc_torso(nama, dx, -0.030, dz, 0.04, 0.04, 0.010, motif_m, "motif")

# ================= 6. KARAKTER (4 orang, resep desa) ========================
# Warna ikut video referensi (frame-20): Yusuf kemeja putih + peluit kuning;
# Istri hijab magenta + daster oranye; RT batik cokelat + peci; Lastri
# jilbab ungu tua + daster batik ungu-cokelat (beda jelas dari Istri).
PUTIH = (0.93, 0.93, 0.90)
ORANYE_DASTER = (0.78, 0.42, 0.20)
MAGENTA = (0.78, 0.16, 0.42)
BATIK_COKELAT = (0.55, 0.35, 0.18)
DASTER_UNGU = (0.42, 0.28, 0.38)
JILBAB_UNGU = (0.42, 0.22, 0.52)

if K_MODE == "karakter_interior":
    char_desa(-38.0, -1.2, 0.05, 0, 'tegak', PUTIH, 'rambut', 'yusuf')
    tambah_peluit('yusuf')
    char_desa(-36.2, -1.2, 0.05, 0, 'tegak', ORANYE_DASTER, 'jilbab',
              'istri', top_color=MAGENTA)
    tambah_motif_daster('istri')
    print("[KARAKTER] interior: yusuf (-38.0,-1.2,0.05) + istri (-36.2,-1.2,0.05)")
elif K_MODE == "karakter_eksterior":
    char_desa(-8.2, 0.6, 0.06, 0, 'tegak', PUTIH, 'rambut', 'yusuf')
    tambah_peluit('yusuf')
    char_desa(-8.2, -0.6, 0.06, 0, 'tegak', BATIK_COKELAT, 'peci', 'pakrt')
    tambah_uban('pakrt')
    tambah_pola_batik('pakrt')
    print("[KARAKTER] eksterior: yusuf (-8.2,0.6,0.06) + pakrt (-8.2,-0.6,0.06)")
elif K_MODE == "karakter_lastri":
    char_desa(-8.0, 1.2, 0.06, 0, 'tegak', DASTER_UNGU, 'jilbab',
              'lastri', top_color=JILBAB_UNGU)
    tambah_pola_batik('lastri')
    print("[KARAKTER] lastri: (-8.0,1.2,0.06)")

bpy.context.view_layer.update()
print("[KARAKTER] mode=%s selesai dalam %.1fs" % (K_MODE, time.time() - T_KAR))
