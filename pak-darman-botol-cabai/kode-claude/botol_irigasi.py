"""Botol bekas 600 ml terbalik untuk irigasi tetes cabai. Blender 4.5 LTS, EEVEE, tanpa aset eksternal.

Pakai:
    import botol_irigasi as bi
    bi.siapkan_render()                      # sekali per scene: Standard, matahari, outline
    r = bi.buat_botol_irigasi("A", (0, 0, 0), 1.0, warna_tutup="merah", warna_label="ceria")

Uji headless:
    blender -b --factory-startup -P botol_irigasi.py -- --uji
X-ray bedengan (air meresap ke akar cabai) + kamera penuh & close-up:
    s, root, kam_penuh, kam_dekat = bi.scene_xray()     # scene baru
    r = bi.buat_xray_bedengan("X", (0, 0, 0.2))         # atau di scene sendiri
Satuan meter (tinggi botol 23 cm). Depan botol menghadap -Y, ajir bambu di +Y.
"""
import math
import os
import random
import sys
import zlib

import bpy
import bmesh  # harus setelah bpy (modul pip)
from mathutils import Vector

P = "BTL_"
H0 = 0.070          # tinggi dasar tutup (lubang tetes) di atas tanah
ISI = 0.70          # porsi volume air
ARAH_MATAHARI = Vector((-0.55, -0.60, 0.58)).normalized()   # menuju matahari

WARNA_TUTUP = {"merah": "#E5322D", "biru": "#2476D2", "hijau": "#2FA45A",
               "kuning": "#F5B81F", "ungu": "#8A55C8"}
# (latar, gelombang, aksen, titik)
WARNA_LABEL = {
    "ceria":  ("#FFD23F", "#2EC4B6", "#EF476F", "#FFFFFF"),
    "segar":  ("#8ED16F", "#FFFFFF", "#1F8A70", "#FFE66D"),
    "senja":  ("#FF9F5A", "#7B5EA7", "#FFE08A", "#FFFFFF"),
    "laut":   ("#4CB7E8", "#F4F1DE", "#1D5FA8", "#FF7A59"),
}

# Profil (tinggi dari dasar tutup, radius). Botol sudah dalam posisi terbalik.
PROFIL_BADAN = [
    (0.016, 0.0130), (0.022, 0.0130), (0.023, 0.0166), (0.026, 0.0166), (0.027, 0.0132),
    (0.034, 0.0136), (0.044, 0.0185), (0.056, 0.0262), (0.068, 0.0310), (0.078, 0.0325),
    (0.138, 0.0325), (0.142, 0.0305), (0.147, 0.0325), (0.154, 0.0305), (0.159, 0.0325),
    (0.166, 0.0305), (0.171, 0.0325), (0.208, 0.0325), (0.220, 0.0305), (0.228, 0.0240),
    (0.230, 0.0150), (0.227, 0.0070),          # pantat botol + bibir lubang isi ulang
]


# ---------------------------------------------------------------- warna & material
def lin(hex_, kali=1.0):
    def f(c):
        return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4
    h = hex_.lstrip("#")
    return tuple(f(min(1.0, int(h[i:i + 2], 16) / 255 * kali)) for i in (0, 2, 4)) + (1.0,)


class NT:
    """Pembantu kecil untuk menyusun node."""
    def __init__(self, mat):
        mat.use_nodes = True
        self.t = mat.node_tree
        self.t.nodes.clear()
        self.out = self.t.nodes.new("ShaderNodeOutputMaterial")

    def n(self, tipe, masuk=None, **prop):
        nd = self.t.nodes.new(tipe)
        for k, v in prop.items():
            setattr(nd, k, v)
        for k, v in (masuk or {}).items():
            if isinstance(v, bpy.types.NodeSocket):
                self.t.links.new(v, nd.inputs[k])
            else:
                nd.inputs[k].default_value = v
        return nd

    def mat_(self, op, a, b=0.0):
        return self.n("ShaderNodeMath", {0: a, 1: b}, operation=op).outputs[0]

    def mix(self, fac, a, b):
        nd = self.n("ShaderNodeMix", data_type="RGBA")
        for idx, v in ((0, fac), (6, a), (7, b)):
            if isinstance(v, bpy.types.NodeSocket):
                self.t.links.new(v, nd.inputs[idx])
            else:
                nd.inputs[idx].default_value = v
        return nd.outputs[2]

    def bump(self, skala, kuat, jarak):
        """Procedural noise + bump. Mengembalikan (nilai_noise, normal)."""
        co = self.n("ShaderNodeTexCoord").outputs["Object"]
        noise = self.n("ShaderNodeTexNoise", {"Vector": co, "Scale": skala, "Detail": 3.0})
        b = self.n("ShaderNodeBump", {"Height": noise.outputs["Fac"], "Strength": kuat,
                                      "Distance": jarak})
        return noise.outputs["Fac"], b.outputs["Normal"]

    def toon(self, terang, gelap, normal=None):
        """Dua nada. Bayangan matahari ikut terbaca lewat Shader to RGB; warna terang tetap persis."""
        d = self.n("ShaderNodeBsdfDiffuse", {"Color": (1, 1, 1, 1)})
        if normal is not None:
            self.t.links.new(normal, d.inputs["Normal"])
        rgb = self.n("ShaderNodeShaderToRGB", {"Shader": d.outputs[0]}).outputs["Color"]
        bw = self.n("ShaderNodeRGBToBW", {"Color": rgb}).outputs[0]
        fac = self.n("ShaderNodeMapRange", {"Value": bw, "From Min": 0.16, "From Max": 0.22}).outputs[0]
        return self.mix(fac, gelap, terang)

    def selesai(self, warna, alpha=None):
        em = self.n("ShaderNodeEmission", {"Color": warna}).outputs[0]
        if alpha is not None:
            tr = self.n("ShaderNodeBsdfTransparent").outputs[0]
            em = self.n("ShaderNodeMixShader", {0: alpha, 1: tr, 2: em}).outputs[0]
        self.t.links.new(em, self.out.inputs["Surface"])


def _mat(nama, bangun, metode=None):
    m = bpy.data.materials.get(P + nama)
    if m:
        return m
    m = bpy.data.materials.new(P + nama)
    bangun(NT(m))
    if metode:
        m.surface_render_method = metode
    return m


def mat_toon(nama, hex_, gelap=0.68, noise=None, alpha=None):
    def bangun(t):
        normal, terang, teduh = None, lin(hex_), lin(hex_, gelap)
        if noise:
            skala, kuat, jarak, variasi = noise
            fac, normal = t.bump(skala, kuat, jarak)
            pilih = t.mat_("GREATER_THAN", fac, 0.55)
            terang = t.mix(pilih, lin(hex_), lin(hex_, 1 + variasi))
            teduh = t.mix(pilih, lin(hex_, gelap), lin(hex_, gelap * (1 + variasi)))
        t.selesai(t.toon(terang, teduh, normal), alpha)
    return _mat(nama, bangun, "DITHERED" if alpha is not None else None)


def mat_plastik():
    def bangun(t):
        tepi = t.n("ShaderNodeLayerWeight", {"Blend": 0.35}).outputs["Facing"]
        rim = t.n("ShaderNodeMapRange", {"Value": tepi, "From Min": 0.45, "From Max": 0.85}).outputs[0]
        alpha = t.mat_("ADD", 0.16, t.mat_("MULTIPLY", rim, 0.34))
        # dua garis kilap vertikal khas kartun, tetap di koordinat botol
        co = t.n("ShaderNodeSeparateXYZ", {0: t.n("ShaderNodeTexCoord").outputs["Object"]})
        sudut = t.mat_("ARCTAN2", co.outputs["Y"], co.outputs["X"])
        kilap = None
        for pusat, lebar in ((-2.25, 0.11), (-1.98, 0.035)):
            g = t.mat_("LESS_THAN", t.mat_("ABSOLUTE", t.mat_("SUBTRACT", sudut, pusat)), lebar)
            kilap = g if kilap is None else t.mat_("MAXIMUM", kilap, g)
        warna = t.mix(kilap, lin("#BFE6F5"), lin("#FFFFFF"))
        alpha = t.mat_("MAXIMUM", alpha, t.mat_("MULTIPLY", kilap, 0.75))
        t.selesai(warna, alpha)
    m = _mat("plastik", bangun, "BLENDED")
    m.use_transparency_overlap = False
    m.use_backface_culling = True
    return m


def mat_label(varian):
    latar, ombak, aksen, titik = WARNA_LABEL[varian]

    def bangun(t):
        co = t.n("ShaderNodeSeparateXYZ", {0: t.n("ShaderNodeTexCoord").outputs["Object"]})
        x, y, z = (co.outputs[i] for i in "XYZ")
        u = t.mat_("ARCTAN2", y, x)
        h = t.mat_("SUBTRACT", z, H0)
        gel = t.mat_("ADD", 0.104, t.mat_("MULTIPLY", t.mat_("SINE", t.mat_("MULTIPLY", u, 6.0)), 0.006))

        def warna(kali):
            c = t.mix(t.mat_("LESS_THAN", h, gel), lin(latar, kali), lin(ombak, kali))
            aks = t.mat_("MAXIMUM", t.mat_("LESS_THAN", h, 0.089), t.mat_("GREATER_THAN", h, 0.128))
            c = t.mix(aks, c, lin(aksen, kali))
            # bulatan berulang di bagian atas label
            du = t.mat_("MULTIPLY", t.mat_("SUBTRACT", t.mat_("FRACT", t.mat_("MULTIPLY", u, 8 / math.tau)), 0.5),
                        0.0325 * math.tau / 8)
            dz = t.mat_("SUBTRACT", h, 0.118)
            jarak = t.mat_("SQRT", t.mat_("ADD", t.mat_("MULTIPLY", du, du), t.mat_("MULTIPLY", dz, dz)))
            return t.mix(t.mat_("LESS_THAN", jarak, 0.0055), c, lin(titik, kali))

        fac, normal = t.bump(520.0, 0.6, 0.0015)         # serat kertas
        serat = t.mix(t.mat_("GREATER_THAN", fac, 0.57), warna(1.0), warna(0.94))
        t.selesai(t.toon(serat, warna(0.70), normal))
    return _mat("label_" + varian, bangun)


def mat_bayang(nama, hex_, radius, kuat):
    """Decal radial lembut untuk AO kontak / tanah basah."""
    def bangun(t):
        co = t.n("ShaderNodeTexCoord").outputs["Object"]
        d = t.n("ShaderNodeVectorMath", {0: co}, operation="LENGTH").outputs["Value"]
        a = t.n("ShaderNodeMapRange", {"Value": d, "From Min": radius * 0.25, "From Max": radius,
                                       "To Min": kuat, "To Max": 0.0},
                interpolation_type="SMOOTHSTEP").outputs[0]
        t.selesai(lin(hex_), a)
    return _mat(nama, bangun, "BLENDED")


# ---------------------------------------------------------------- geometri
def _mesh(nama, verts, faces, mat, halus=True):
    me = bpy.data.meshes.get(P + nama)
    if me:
        return me                       # mesh dipakai bersama antar instans
    me = bpy.data.meshes.new(P + nama)
    me.from_pydata(verts, [], faces)
    bm = bmesh.new()
    bm.from_mesh(me)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(me)
    bm.free()
    for f in me.polygons:
        f.use_smooth = halus
    me.set_sharp_from_angle(angle=math.radians(40))
    me.materials.append(mat)
    return me


def _lathe(nama, profil, mat, seg=48, gerigi=0.0, **kw):
    """profil = [(z, r)]; r == 0 menjadi satu titik kutub."""
    verts, cincin, faces = [], [], []
    for z, r in profil:
        if r <= 0:
            cincin.append([len(verts)])
            verts.append((0, 0, z))
            continue
        mulai = len(verts)
        for i in range(seg):
            a = math.tau * i / seg
            rr = r + (gerigi if i % 2 else 0.0)
            verts.append((rr * math.cos(a), rr * math.sin(a), z))
        cincin.append(list(range(mulai, mulai + seg)))
    for a, b in zip(cincin, cincin[1:]):
        for i in range(seg):
            j = (i + 1) % seg
            if len(a) == 1:
                faces.append((a[0], b[j], b[i]))
            elif len(b) == 1:
                faces.append((a[i], a[j], b[0]))
            else:
                faces.append((a[i], a[j], b[j], b[i]))
    return _mesh(nama, verts, faces, mat, **kw)


def _torus(nama, R, r, mat, seg=40, sisi=8):
    verts, faces = [], []
    for i in range(seg):
        a = math.tau * i / seg
        for k in range(sisi):
            b = math.tau * k / sisi
            d = R + r * math.cos(b)
            verts.append((d * math.cos(a), d * math.sin(a), r * math.sin(b)))
    for i in range(seg):
        for k in range(sisi):
            a, b = i * sisi + k, ((i + 1) % seg) * sisi + k
            c, d = ((i + 1) % seg) * sisi + (k + 1) % sisi, i * sisi + (k + 1) % sisi
            faces.append((a, b, c, d))
    return _mesh(nama, verts, faces, mat)


def _radius_pada(h, profil):
    for (z0, r0), (z1, r1) in zip(profil, profil[1:]):
        if z0 <= h <= z1 and z1 > z0:
            return r0 + (r1 - r0) * (h - z0) / (z1 - z0)
    return profil[-1][1]


def profil_air(isi=ISI, n=600):
    """Cari tinggi muka air sehingga volumenya = isi x volume dalam botol."""
    luar = PROFIL_BADAN[:-1]            # tanpa bibir lubang yang berbalik turun
    z0, z1 = luar[0][0], luar[-1][0]
    dz = (z1 - z0) / n
    vol = [math.pi * (_radius_pada(z0 + (i + .5) * dz, luar) - 0.0012) ** 2 * dz for i in range(n)]
    total, jml = sum(vol), 0.0
    for i, v in enumerate(vol):
        if jml + v >= isi * total:
            muka = z0 + (i + (isi * total - jml) / v) * dz
            break
        jml += v
    titik = [(z, r - 0.0012) for z, r in luar if z < muka]
    titik.append((muka, _radius_pada(muka, luar) - 0.0012))
    return titik, muka, total


def _koleksi(nama, induk):
    k = bpy.data.collections.get(nama)
    if not k:
        k = bpy.data.collections.new(nama)
        induk.children.link(k)
    return k


def _obj(nama, data, kol, induk, loc=(0, 0, 0), garis=True, bayangan=True):
    o = bpy.data.objects.new(nama, data)
    kol.objects.link(o)
    o.parent = induk
    o.location = loc
    o.visible_shadow = bayangan
    if garis:
        _koleksi(P + "Garis", bpy.context.scene.collection).objects.link(o)
    return o


# ---------------------------------------------------------------- aset utama
def buat_botol_irigasi(nama, lokasi=(0, 0, 0), skala=1.0, warna_tutup="merah",
                       warna_label="ceria", pakai_tanah=True, animasi=True, ukuran_tetes=1.0):
    """Buat satu botol irigasi lengkap. Mengembalikan Empty root."""
    kol = _koleksi(P + "Aset", bpy.context.scene.collection)
    root = bpy.data.objects.new(P + nama, None)
    root.empty_display_size = 0.05
    kol.objects.link(root)
    root.location, root.scale = lokasi, (skala,) * 3
    root["warna_tutup"], root["warna_label"] = warna_tutup, warna_label
    rng = random.Random(zlib.crc32(nama.encode()))

    def obj(bagian, data, **kw):
        return _obj(f"{root.name}_{bagian}", data, kol, root, **kw)

    # badan bening + air 70%
    obj("badan", _lathe("badan", [(H0 + z, r) for z, r in PROFIL_BADAN], mat_plastik()), bayangan=False)
    titik, muka, _ = profil_air()
    air = [(H0 + z, r) for z, r in titik]
    mat_air = mat_toon("air", "#43B5EE", 0.80, alpha=0.62)
    obj("air", _lathe("air", air, mat_air), garis=False)
    obj("muka_air", _lathe("muka_air", [air[-1], (air[-1][0], 0.0)],
                           mat_toon("muka_air", "#A8E4FF", 0.85, alpha=0.85), halus=False), garis=False)
    root["tinggi_air"] = H0 + muka
    obj("lubang_isi", _torus("lubang_isi", 0.0072, 0.0014, mat_toon("bibir", "#D8F1FB")),
        loc=(0, 0, H0 + 0.2272))

    # tutup bergerigi berlubang di tengah (lubang tembus r = 2 mm)
    mt = mat_toon("tutup_" + warna_tutup, WARNA_TUTUP[warna_tutup])
    obj("tutup", _lathe("tutup_" + warna_tutup,
                        [(H0 + .020, .0142), (H0 + .019, .0162), (H0 + .002, .0162),
                         (H0, .0145), (H0, .0022), (H0 + .006, .0022)],
                        mt, seg=56, gerigi=0.0006, halus=False))
    obj("lubang", _lathe("lubang", [(H0 + .0061, .0023), (H0 + .0061, 0)],
                         mat_toon("gelap", "#1B1512"), seg=16), garis=False)

    # label kertas
    obj("label", _lathe("label_" + warna_label,
                        [(H0 + .082, .0331), (H0 + .135, .0331)], mat_label(warna_label), seg=96))

    # ajir bambu tertancap + dua tali pengikat
    bambu = mat_toon("bambu", "#C9A458", 0.66, noise=(180.0, 0.5, 0.002, 0.08))
    y_ajir = 0.0395
    obj("ajir", _lathe("ajir", [(-.035, 0), (-.02, .0062), (.29, .0056), (.292, 0)], bambu, seg=14),
        loc=(0, y_ajir, 0))
    for i, z in enumerate((.075, .112, .165, .225)):
        obj(f"ruas{i}", _torus("ruas", .0060, .0012, mat_toon("ruas", "#9C7A38"), 20, 6),
            loc=(0, y_ajir, z))
    tali = mat_toon("tali", "#3B3F46")
    for i, h in enumerate((0.063, 0.190)):
        r = _radius_pada(h, PROFIL_BADAN[:-1])
        obj(f"tali{i}", _torus(f"tali{i}", r + .0015, .0013, tali), loc=(0, 0, H0 + h))
        obj(f"simpul{i}", _torus(f"simpul{i}", .0072, .0013, tali, 20, 6), loc=(0, y_ajir, H0 + h))

    # tetesan: satu menggantung, dua jatuh
    tetes = _lathe("tetes", [(-.0042, 0), (-.0033, .0026), (-.0012, .0036), (.0012, .0028),
                             (.0042, .0012), (.0068, 0)],
                   mat_toon("tetes", "#2FA8F0", 0.78), seg=20)
    u = ukuran_tetes
    kilap = _lathe("kilap", [(-.0014, 0), (-.0007, .0006), (.0007, .0006), (.0014, 0)],
                   mat_toon("kilap", "#FFFFFF", 1.0), seg=8)

    def tetes_baru(bagian, z):
        o = obj(bagian, tetes, loc=(0, 0, z), bayangan=False)
        o.scale = (u,) * 3
        k = obj(bagian + "_kilap", kilap, loc=(-.0016, -.0037, -.0006), garis=False, bayangan=False)
        k.parent = o
        return o

    tetes_baru("tetes_gantung", H0 - .0066 * u)
    z_atas, z_bawah, periode = H0 - .0175 * u, .0050 * u, 18
    fase = rng.randrange(periode)
    for i in range(2 if u < 1.5 else 1):       # tetesan besar: cukup satu yang jatuh, agar tidak bertumpuk
        o = tetes_baru(f"tetes{i}", z_atas - (z_atas - z_bawah) * (0.45, 0.80)[i])
        if animasi:                      # jatuh dipercepat (z = t^2), berulang
            mulai = 1 - fase - i * periode // 2
            for k in range(7):
                t = k / 6
                o.location.z = z_atas - (z_atas - z_bawah) * t * t
                o.keyframe_insert("location", index=2, frame=mulai + t * periode)
            for fc in o.animation_data.action.fcurves:
                for kp in fc.keyframe_points:
                    kp.interpolation = "LINEAR"
                fc.modifiers.new("CYCLES")

    # tanah: gundukan noise + bump, bercak basah, AO kontak, percikan
    if pakai_tanah:
        tanah = mat_toon("tanah", "#96603A", 0.62, noise=(160.0, 1.0, 0.006, 0.14))
        obj("tanah", _lathe("tanah", [(.0030, 0), (.0030, .060), (.0012, .095), (-.004, .112)],
                            tanah, seg=64), garis=False, bayangan=False)
        kerikil = _lathe("kerikil", [(-.004, 0), (-.002, .0055), (.0025, .0048), (.0045, 0)],
                         mat_toon("kerikil", "#7A4B2E"), seg=8, halus=False)
        for i in range(14):
            a, d = rng.uniform(0, math.tau), rng.uniform(.045, .095)
            o = obj(f"kerikil{i}", kerikil, loc=(d * math.cos(a), d * math.sin(a), .0035), garis=False)
            o.scale = (rng.uniform(.6, 1.3),) * 3
    lantai = 0.0034 if pakai_tanah else 0.0006

    def decal(bagian, mat, r, loc):
        obj(bagian, _lathe(bagian, [(0, r), (0, 0)], mat, seg=32), loc=loc, garis=False, bayangan=False)

    decal("basah", mat_bayang("basah", "#3E2415", .034, .80), .034, (0, 0, lantai))
    decal("ao", mat_bayang("ao", "#1E0F08", .024, .90), .024, (0, y_ajir, lantai + .0002))
    obj("riak", _torus("riak", .0095, .0008, mat_toon("tetes", "#2FA8F0", 0.78), 32, 6),
        loc=(0, 0, lantai + .001), garis=False, bayangan=False)
    return root


# ---------------------------------------------------------------- scene
def siapkan_render(scene=None, lebar=1080, tinggi=1920, tebal_garis=1.4):
    """Standard view transform, matahari berbayang, outline Freestyle hitam tipis."""
    s = scene or bpy.context.scene
    s.render.engine = "BLENDER_EEVEE_NEXT"
    s.eevee.taa_render_samples = 64
    s.eevee.use_shadows = True
    s.render.resolution_x, s.render.resolution_y = lebar, tinggi
    s.render.dither_intensity = 0.0
    s.view_settings.view_transform = "Standard"
    s.view_settings.look = "None"
    s.view_settings.exposure, s.view_settings.gamma = 0.0, 1.0

    m = bpy.data.objects.get(P + "Matahari")
    if not m:
        data = bpy.data.lights.new(P + "Matahari", "SUN")
        m = bpy.data.objects.new(P + "Matahari", data)
        s.collection.objects.link(m)
    m.data.energy = math.pi             # permukaan putih menghadap matahari = 1.0
    m.data.angle = math.radians(0.5)
    m.data.use_shadow = True
    m.data.shadow_maximum_resolution = 0.0005
    m.rotation_euler = ARAH_MATAHARI.to_track_quat("Z", "Y").to_euler()

    # langit hanya terlihat kamera, tidak ikut menerangi (supaya palet tidak bergeser)
    w = bpy.data.worlds.get(P + "Langit") or bpy.data.worlds.new(P + "Langit")
    s.world = w
    w.use_nodes = True
    n, ln = w.node_tree.nodes, w.node_tree.links
    n.clear()
    jalur, bg, out = n.new("ShaderNodeLightPath"), n.new("ShaderNodeBackground"), n.new("ShaderNodeOutputWorld")
    mix = n.new("ShaderNodeMix")
    mix.data_type = "RGBA"
    mix.inputs[6].default_value = (0, 0, 0, 1)
    mix.inputs[7].default_value = lin("#CDEBFA")
    ln.new(jalur.outputs["Is Camera Ray"], mix.inputs[0])
    ln.new(mix.outputs[2], bg.inputs["Color"])
    ln.new(bg.outputs[0], out.inputs["Surface"])

    s.render.use_freestyle = True
    s.render.line_thickness_mode = "ABSOLUTE"
    s.render.line_thickness = tebal_garis
    fs = s.view_layers[0].freestyle_settings
    for rusak in [l for l in fs.linesets if l.linestyle is None]:
        fs.linesets.remove(rusak)
    ls = fs.linesets.get(P + "garis") or fs.linesets.new(P + "garis")
    ls.select_silhouette = ls.select_border = True
    ls.select_crease = ls.select_contour = ls.select_external_contour = False
    ls.select_material_boundary = False
    ls.select_by_collection = True
    ls.collection = _koleksi(P + "Garis", s.collection)
    ls.linestyle.color = (0.012, 0.008, 0.006)
    ls.linestyle.thickness = tebal_garis
    atur_bloom(s)
    return s


def atur_bloom(scene=None):
    """Bloom (compositor) aktif HANYA bila ada objek bertanda obj["sumber_cahaya"] = True.
    Panggil ulang setelah menambah/menghapus lampu pijar, lentera, dsb. Lampu matahari tidak dihitung."""
    s = scene or bpy.context.scene
    ada = any(o.get("sumber_cahaya") and not o.hide_render for o in s.objects)
    t = s.node_tree
    gl = t.nodes.get(P + "glare") if t else None
    if gl:                               # lepas glare lama, sambungkan ulang jalurnya
        asal = gl.inputs["Image"].links[0].from_socket
        for ke in [l.to_socket for l in gl.outputs["Image"].links]:
            t.links.new(asal, ke)
        t.nodes.remove(gl)
        if s.get(P + "komposit_milik_kita"):
            s.use_nodes = False          # kembali seperti semula
    if not ada:
        return False
    milik_kita = not s.use_nodes         # compositor milik pengguna tidak dihapus
    s.use_nodes = True
    s[P + "komposit_milik_kita"] = milik_kita
    t = s.node_tree
    if milik_kita:
        t.nodes.clear()
    out = next((n for n in t.nodes if n.type == "COMPOSITE"), None) or t.nodes.new("CompositorNodeComposite")
    if out.inputs["Image"].links:
        asal = out.inputs["Image"].links[0].from_socket
    else:
        asal = t.nodes.new("CompositorNodeRLayers").outputs["Image"]
    gl = t.nodes.new("CompositorNodeGlare")
    gl.name = P + "glare"
    gl.glare_type = "BLOOM"
    gl.inputs["Threshold"].default_value = 1.05     # warna kartun (<= 1.0) tidak ikut bloom
    gl.inputs["Strength"].default_value = 0.5
    t.links.new(asal, gl.inputs["Image"])
    t.links.new(gl.outputs["Image"], out.inputs["Image"])
    return True


# ---------------------------------------------------------------- X-ray bedengan
DALAM = 0.200                       # tinggi bedengan; permukaan tanah di z = 0
X_CABAI = 0.085
# akar (x, z): pangkal -> ujung
AKAR = {
    "tunggang": [(.085, 0), (.083, -.045), (.088, -.095), (.082, -.158)],
    "kiri1":    [(.084, -.018), (.062, -.030), (.042, -.050), (.020, -.055)],
    "kiri2":    [(.083, -.047), (.060, -.070), (.038, -.090), (.008, -.098)],
    "kiri3":    [(.087, -.088), (.066, -.112), (.048, -.135), (.022, -.145)],
    "kanan1":   [(.084, -.022), (.108, -.036), (.128, -.060), (.146, -.064)],
    "kanan2":   [(.087, -.080), (.108, -.100), (.118, -.125), (.138, -.136)],
}
# jalur air: dari titik jatuh tetes ke ujung akar
ALIRAN = {
    "a1": [(0, 0), (.001, -.024), (.006, -.044), (.020, -.055)],
    "a2": [(0, 0), (-.003, -.038), (-.008, -.074), (.008, -.098)],
    "a3": [(0, 0), (-.003, -.038), (-.014, -.092), (-.008, -.128), (.022, -.145)],
}


def _halus(titik, n=8):
    """Catmull-Rom melalui semua titik."""
    p = [Vector((x, 0, z)) for x, z in titik]
    p = [p[0] * 2 - p[1]] + p + [p[-1] * 2 - p[-2]]
    hasil = []
    for i in range(1, len(p) - 2):
        a, b, c, d = p[i - 1:i + 3]
        for k in range(n):
            t = k / n
            hasil.append(0.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t
                                + (3 * b - a - 3 * c + d) * t ** 3))
    hasil.append(p[-2])
    return hasil


def _pipa(nama, jalur, r0, r1, mat, sisi=10):
    verts, faces = [], []
    for i, pt in enumerate(jalur):
        arah = (jalur[min(i + 1, len(jalur) - 1)] - jalur[max(i - 1, 0)]).normalized()
        u = Vector((0, 1, 0)).cross(arah).normalized()      # jalur di bidang XZ: cincin tidak terpuntir
        v = arah.cross(u)
        r = r0 + (r1 - r0) * i / (len(jalur) - 1)
        for k in range(sisi):
            a = math.tau * k / sisi
            verts.append(pt + u * (r * math.cos(a)) + v * (r * math.sin(a)))
    for i in range(len(jalur) - 1):
        for k in range(sisi):
            a, b = i * sisi + k, i * sisi + (k + 1) % sisi
            faces.append((a, b, b + sisi, a + sisi))
    faces.append(tuple(range(sisi))[::-1])
    faces.append(tuple(range(len(verts) - sisi, len(verts))))
    return _mesh(nama, verts, faces, mat)


def _bidang(nama, titik, mat):
    return _mesh(nama, titik, [tuple(range(len(titik)))], mat, halus=False)


def _garis_hull(o, tebal=0.0007):
    """Outline 'inverted hull': tetap terlihat di balik tanah transparan (Freestyle tidak bisa)."""
    def bangun(t):
        t.selesai((0.012, 0.008, 0.006, 1))
    hitam = _mat("hull", bangun)
    hitam.use_backface_culling = True
    if len(o.data.materials) < 2:
        o.data.materials.append(hitam)
    md = o.modifiers.new("outline", "SOLIDIFY")
    md.thickness, md.offset = tebal, 1.0
    md.use_flip_normals, md.use_rim = True, False
    md.material_offset = 1


def buat_xray_bedengan(nama, lokasi=(0, 0, 0), skala=1.0, warna_tutup="merah",
                       warna_label="ceria", animasi=True, ukuran_tetes=2.0):
    """Botol + potongan X-ray bedengan + tanaman cabai + akar + jalur resapan. Mengembalikan root."""
    kol = _koleksi(P + "Aset", bpy.context.scene.collection)
    root = bpy.data.objects.new(P + nama, None)
    kol.objects.link(root)
    root.location, root.scale = lokasi, (skala,) * 3
    botol = buat_botol_irigasi(nama + "Botol", (0, 0, 0), 1.0, warna_tutup, warna_label,
                               pakai_tanah=False, animasi=animasi, ukuran_tetes=ukuran_tetes)
    botol.parent = root
    for o in botol.children:                      # diganti tanah bedengan di bawah
        if o.name.rsplit("_", 1)[-1] in ("basah", "ao"):
            bpy.data.objects.remove(o)
    rng = random.Random(7)

    def obj(bagian, data, garis=False, bayangan=False, **kw):
        return _obj(f"{root.name}_{bagian}", data, kol, root, garis=garis, bayangan=bayangan, **kw)

    x0, x1, yf, yb = -.095, .180, -.014, .045
    kotak = lambda y: [(x0, y, -DALAM - .008), (x1, y, -DALAM - .008), (x1, y, 0), (x0, y, 0)]

    # dinding belakang potongan + bagian bedengan yang masih utuh
    dalam = mat_toon("tanah_dalam", "#8A5434", 0.70, noise=(150.0, 1.0, .006, .13))
    atas = mat_toon("tanah_atas", "#96603A", 0.66, noise=(160.0, 1.0, .006, .14))
    obj("dinding", _bidang("dinding", kotak(yb), dalam), garis=True)
    obj("atas_belakang", _bidang("atas_belakang", [(x0, yb, 0), (x1, yb, 0), (x1, .12, 0), (x0, .12, 0)],
                                 atas), garis=True)
    # permukaan bagian depan semi transparan (X-ray dari atas)
    obj("atas_depan", _bidang("atas_depan", [(x0, yf, 0), (x1, yf, 0), (x1, yb, 0), (x0, yb, 0)],
                              mat_toon("atas_xray", "#96603A", 0.66, alpha=0.30)))
    # bingkai potongan: garis tepi + putus-putus penanda "X-ray"
    bingkai = mat_toon("bingkai", "#3A2418", 1.0)
    sudut = [(x0, 0), (x1, 0), (x1, -DALAM), (x0, -DALAM), (x0, 0)]
    for i, (a, b) in enumerate(zip(sudut, sudut[1:])):
        obj(f"tepi{i}", _pipa(f"tepi{i}", [Vector((a[0], yf, a[1])), Vector((b[0], yf, b[1]))],
                              .0011, .0011, bingkai, 8))
    for i in range(40):                           # kerikil di penampang
        kx, kz = rng.uniform(x0 + .01, x1 - .01), rng.uniform(-DALAM + .01, -.01)
        k = obj(f"batu{i}", _lathe("batu", [(-.003, 0), (-.0015, .004), (.0017, .0035), (.003, 0)],
                                   mat_toon("batu", "#B9855A"), seg=8, halus=False),
                loc=(kx, yb - .003, kz))
        k.scale = (rng.uniform(.5, 1.3),) * 3

    # zona basah (bulb resapan), dua lapis
    def lensa(rx, rz, y):
        pts = []
        for i in range(48):
            a = math.tau * i / 48
            z = -rz * .5 * (1 - math.cos(a))      # puncak tepat di titik tetes
            w = rx * math.sin(a) * (1 + .06 * math.sin(5 * a))
            pts.append((w, y, z * 2 - .0005))
        return pts

    obj("basah_luar", _bidang("basah_luar", lensa(.052, .080, .030),
                              mat_toon("basah_luar", "#4E7FA6", 1.0, alpha=0.45)))
    obj("basah_dalam", _bidang("basah_dalam", lensa(.028, .050, .026),
                               mat_toon("basah_dalam", "#5FB4E8", 1.0, alpha=0.50)))

    # akar
    m_akar = mat_toon("akar", "#F6E3B4", 0.80)
    for n, titik in AKAR.items():
        r0 = .0042 if n == "tunggang" else .0024
        o = obj("akar_" + n, _pipa("akar_" + n, _halus(titik), r0, .0010, m_akar))
        _garis_hull(o)
        for j in (1, 2):                          # rambut akar
            x, z = titik[j]
            for k, sisi in enumerate((-1, 1)):
                ujung = [(x, z), (x + sisi * .007, z - .006), (x + sisi * .012, z - .015)]
                h = obj(f"rambut_{n}{j}{k}", _pipa(f"rambut_{n}{j}{k}", _halus(ujung, 4), .0009, .0004, m_akar, 6))
                _garis_hull(h, .0004)

    # jalur air biru + panah + butiran yang mengalir
    m_air = mat_toon("aliran", "#1E9BEF", 0.90)
    butir = _lathe("butir", [(-.0042, 0), (-.003, .003), (0, .0042), (.003, .003), (.0042, 0)],
                   mat_toon("butir", "#8FDBFF", 0.90), seg=12)
    panah = _lathe("panah", [(0, 0), (0, .0062), (.011, 0)], m_air, seg=16, halus=False)
    for idx, (n, titik) in enumerate(ALIRAN.items()):
        jalur = _halus(titik, 12)
        obj("air_" + n, _pipa("air_" + n, [v + Vector((0, -.004, 0)) for v in jalur], .0026, .0018, m_air))
        for j, f in enumerate((0.55, 0.93)):
            k = int(f * (len(jalur) - 2))
            q = obj(f"panah_{n}{j}", panah, loc=jalur[k] + Vector((0, -.004, 0)))
            q.rotation_euler = (jalur[k + 1] - jalur[k]).to_track_quat("Z", "Y").to_euler()
            _garis_hull(q, .0006)
        for j in range(3):
            o = obj(f"butir_{n}{j}", butir, loc=jalur[int((j + .4) / 3 * (len(jalur) - 1))]
                    + Vector((0, -.008, 0)))
            _garis_hull(o, .0005)
            if animasi:                           # butir menyusuri jalur, berulang 48 frame
                for k in range(13):
                    pos = jalur[int(k / 12 * (len(jalur) - 1))]
                    o.location = pos + Vector((0, -.008, 0))
                    o.keyframe_insert("location", frame=1 - j * 16 - idx * 5 + k * 4)
                for fc in o.animation_data.action.fcurves:
                    for kp in fc.keyframe_points:
                        kp.interpolation = "LINEAR"
                    fc.modifiers.new("CYCLES")

    # percikan di titik jatuh
    pecah = bpy.data.meshes[P + "tetes"]
    for i, (dx, dz, rot) in enumerate(((-.022, .009, -.9), (-.013, .018, -.5), (.013, .018, .5), (.022, .009, .9))):
        o = obj(f"percik{i}", pecah, loc=(dx, -.004, dz), garis=True)
        o.rotation_euler.y, o.scale = rot, (.9,) * 3

    # tanaman cabai
    hijau = mat_toon("batang", "#4F9A3A", 0.70)
    obj("batang", _pipa("batang", _halus([(X_CABAI, -.002), (.090, .060), (.084, .130), (.090, .205)]),
                        .0045, .0022, hijau), garis=True, bayangan=True)
    profil = [(0, 0), (.16, .25), (.40, .36), (.66, .28), (.86, .13), (1.0, 0)]
    daun_v = [(t, 0, w) for t, w in profil] + [(t, 0, -w) for t, w in profil[-2:0:-1]]
    m_daun = mat_toon("daun", "#5DBB46", 0.68, noise=(70.0, .5, .004, .07))
    urat = mat_toon("urat", "#2F6B28", 1.0)
    daun = _bidang("daun", daun_v, m_daun)
    tulang = _pipa("tulang", [Vector((0, -.012, 0)), Vector((.8, -.012, 0))], .016, .004, urat, 6)
    for i, (z, x, sudut_d, pj) in enumerate(((.065, .089, 200, .055), (.085, .089, -20, .065),
                                              (.130, .084, 165, .060), (.155, .085, 15, .062),
                                              (.190, .088, 140, .052), (.200, .089, 40, .050),
                                              (.205, .090, 92, .048))):
        for bagian, me in (("daun", daun), ("tulang", tulang)):
            o = obj(f"{bagian}{i}", me, loc=(x, .004 * (i % 2), z), garis=bagian == "daun", bayangan=True)
            o.rotation_euler.y, o.scale = -math.radians(sudut_d), (pj,) * 3
    buah = [(-.052, 0), (-.046, .0028), (-.030, .0060), (-.010, .0072), (-.002, .0055), (0, 0)]
    cabai = _lathe("cabai", buah, mat_toon("cabai", "#E5322D"), seg=16)
    topi = _lathe("topi", [(-.004, 0), (-.003, .0060), (.002, .0035), (.010, .0012), (.011, 0)], hijau, seg=10)
    for i, (x, z, r) in enumerate(((.066, .112, .25), (.111, .132, -.30), (.072, .172, .15))):
        for bagian, me in (("cabai", cabai), ("topi", topi)):
            o = obj(f"{bagian}{i}", me, loc=(x, -.008, z), garis=True, bayangan=True)
            o.rotation_euler.y = r

    for bagian, x, y, r in (("ao_batang", X_CABAI, 0, .022), ("ao_ajir", 0, .0395, .022)):
        obj(bagian, _lathe(bagian, [(0, r), (0, 0)], mat_bayang(bagian, "#1E0F08", r, .9), seg=32),
            loc=(x, y, .0008 if y == 0 else .0010))
    return root


def buat_kamera(nama, target, lebar_ortho, miring=7.0, scene=None):
    """Kamera ortografik dari depan (-Y). lebar_ortho = ukuran sisi terpanjang gambar (m)."""
    s = scene or bpy.context.scene
    cam = bpy.data.objects.new(P + nama, bpy.data.cameras.new(P + nama))
    s.collection.objects.link(cam)
    cam.data.type, cam.data.ortho_scale = "ORTHO", lebar_ortho
    cam.data.clip_start = .01
    a = math.radians(miring)
    cam.location = Vector(target) + Vector((0, -math.cos(a), math.sin(a)))
    cam.rotation_euler = (math.radians(90) - a, 0, 0)
    return cam


def scene_xray():
    """Scene siap render: root, kamera penuh, kamera close-up."""
    bpy.ops.wm.read_factory_settings(use_empty=True)
    s = siapkan_render(lebar=1080, tinggi=1920)
    root = buat_xray_bedengan("Xray")
    penuh = buat_kamera("kam_penuh", (.042, 0, .035), .545)
    dekat = buat_kamera("kam_dekat", (.012, 0, .005), .230)
    s.camera = penuh
    jatuh = next(o for o in bpy.data.objects if o.name.endswith("Botol_tetes0"))

    def jarak(f):                                 # pilih frame saat tetes berada di tengah lintasan
        s.frame_set(f)
        return abs(jatuh.location.z - .024)

    s.frame_set(min(range(1, 19), key=jarak))
    return s, root, penuh, dekat


# ---------------------------------------------------------------- uji headless
def uji():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    s = siapkan_render(lebar=900, tinggi=900)
    a = buat_botol_irigasi("A", (0, 0, 0))
    b = buat_botol_irigasi("B", (-0.17, 0.09, 0), 0.9, "biru", "segar")
    c = buat_botol_irigasi("C", (0.17, 0.09, 0), 0.9, "kuning", "laut")
    bpy.context.view_layer.update()

    anak = {o.name.split("_", 2)[2]: o for o in a.children}
    anak_b = {o.name.split("_", 2)[2]: o for o in b.children}
    assert a.type == "EMPTY" and {"badan", "air", "label", "tutup", "tanah", "ao"} <= anak.keys()
    assert anak["badan"].data == anak_b["badan"].data, "mesh harus dipakai bersama"
    assert anak["tutup"].data != anak_b["tutup"].data, "varian tutup harus beda"
    _, muka, total = profil_air()
    bm = bmesh.new()
    bm.from_mesh(anak["air"].data)
    bmesh.ops.holes_fill(bm, edges=bm.edges)
    rasio = abs(bm.calc_volume()) / total
    bm.free()
    assert abs(rasio - ISI) < 0.02, rasio
    assert s.view_settings.view_transform == "Standard"
    assert atur_bloom(s) is False and not s.use_nodes
    s.frame_set(1)
    z1 = anak["tetes0"].location.z
    s.frame_set(5)
    assert anak["tetes0"].location.z != z1, "tetes harus bergerak"

    lampu = bpy.data.objects.new("uji_lampu", None)
    s.collection.objects.link(lampu)
    lampu["sumber_cahaya"] = True
    assert atur_bloom(s) is True
    bpy.data.objects.remove(lampu)
    assert atur_bloom(s) is False and not s.use_nodes

    cam = bpy.data.objects.new("uji_kamera", bpy.data.cameras.new("uji_kamera"))
    s.collection.objects.link(cam)
    cam.data.lens = 70
    target = Vector((0, 0.02, 0.135))
    cam.location = target + Vector((0.12, -0.92, 0.33))
    cam.rotation_euler = (target - cam.location).to_track_quat("-Z", "Y").to_euler()
    s.camera = cam
    lantai = bpy.data.meshes.new("uji_lantai")
    lantai.from_pydata([(-3, -3, -.005), (3, -3, -.005), (3, 3, -.005), (-3, 3, -.005)], [], [(0, 1, 2, 3)])
    lantai.materials.append(mat_toon("tanah", "#96603A"))
    s.collection.objects.link(bpy.data.objects.new("uji_lantai", lantai))
    s.frame_set(4)

    s.render.filepath = os.path.abspath("uji_botol.png")
    bpy.ops.render.render(write_still=True)
    assert os.path.getsize(s.render.filepath) > 10_000
    print(f"LULUS: air {rasio:.1%}, muka air {100 * (H0 + muka):.1f} cm, render -> {s.render.filepath}")


def uji_xray():
    s, root, penuh, dekat = scene_xray()
    frame_diam = s.frame_current
    for n, jalur in ALIRAN.items():
        assert jalur[0] == (0, 0), "air harus mulai di titik tetes"
        assert any(jalur[-1] == a[-1] for a in AKAR.values()), f"{n} tidak sampai ke akar"
    nama = {o.name for o in root.children}
    assert {root.name + x for x in ("_dinding", "_akar_tunggang", "_air_a1", "_batang")} <= nama
    botol = next(o for o in root.children if o.type == "EMPTY")
    tetes = next(o for o in botol.children if o.name.endswith("_tetes0"))
    assert tetes.scale.x == 2.0
    butir = bpy.data.objects[root.name + "_butir_a10"]
    awal = butir.location.copy()
    s.frame_set(frame_diam + 10)
    assert (butir.location - awal).length > .002, "butir air harus mengalir"
    assert not atur_bloom(s)
    s.frame_set(frame_diam)
    for cam, berkas, ukuran in ((penuh, "xray_penuh.png", (1080, 1920)), (dekat, "xray_closeup.png", (1080, 1080))):
        s.camera = cam
        s.render.resolution_x, s.render.resolution_y = ukuran
        s.render.filepath = os.path.abspath(berkas)
        bpy.ops.render.render(write_still=True)
        assert os.path.getsize(s.render.filepath) > 10_000
    print("LULUS X-RAY")


if __name__ == "__main__" and "--uji" in sys.argv:
    uji()
    uji_xray()
