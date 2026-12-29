# -*- coding: utf-8 -*-
"""
BIMA KECIL - anak laki-laki 7 tahun, 1990-an, kartun flat garis hitam tipis.
Blender 4.5 LTS / 5.x, headless, tanpa aset eksternal, tanpa add-on.

JALANKAN
  blender -b --python bima_kecil.py -- --render bima.png --blend bima.blend

PAKAI DARI SKRIP LAIN
  import bima_kecil as bk
  hidup = bk.buat_bima_kecil(alpha=1.0)      # flashback, menangis + menggenggam
  hantu = bk.buat_bima_kecil(alpha=0.30)     # sosok misterius, menunjuk
  bk.atur_pose(hidup, "menangis")            # berdiri|menggenggam|menunjuk|menangis|bicara
  bk.animasi_bicara(hidup, 1, 72)            # mulut bergerak
  bk.tangan_ayah(hidup)                      # tangan dewasa (opsional) untuk digenggam
  bk.siapkan_render(bpy.context.scene)       # Standard + Bloom

Arah hadap: -Y. Kiri karakter = +X. Origin root di telapak kaki (z = 0).
Jangan menskala root secara tidak seragam. Ubah posisi/rotasi root SEBELUM atau
SESUDAH atur_pose, keduanya aman.
"""
import bpy, bmesh, math, sys, random
from mathutils import Vector, Matrix, Quaternion

L_ATAS, L_BAWAH, L_TELAPAK = 0.160, 0.150, 0.045   # panjang lengan (m)
SIKU_MAKS = math.radians(100.0)
R_KEPALA = 0.218
PUSAT_KEPALA = 0.212          # tinggi pusat kepala dari sendi leher
GARIS = 0.0038                # tebal garis luar (m)
ARAH_MULUT = Vector((0.0, -1.0, -0.50)).normalized()


# =====================================================================
# MATERIAL
# =====================================================================
def _node(nt, tipe, **kw):
    n = nt.nodes.new(tipe)
    for k, v in kw.items():
        setattr(n, k, v)
    return n


def _math(nt, op, a, b=None):
    n = _node(nt, "ShaderNodeMath", operation=op)
    for i, v in enumerate((a, b)):
        if v is None:
            continue
        if isinstance(v, (int, float)):
            n.inputs[i].default_value = v
        else:
            nt.links.new(v, n.inputs[i])
    return n.outputs[0]


def mat_kartun(nama, warna, alpha=1.0, noda=0.10, bump=0.25, skala=35.0,
               emisi=0.12, logam=0.0, warna_noda=None):
    """Warna flat + Procedural Noise (noda lusuh) + Bump. alpha<1 = mode hantu."""
    kunci = f"BIMA_{nama}_{int(round(alpha * 100))}"
    if kunci in bpy.data.materials:
        return bpy.data.materials[kunci]
    hantu = alpha < 0.999
    m = bpy.data.materials.new(kunci)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    out = _node(nt, "ShaderNodeOutputMaterial")
    bsdf = _node(nt, "ShaderNodeBsdfPrincipled")
    tc = _node(nt, "ShaderNodeTexCoord")
    noise = _node(nt, "ShaderNodeTexNoise")
    noise.inputs["Scale"].default_value = skala
    noise.inputs["Detail"].default_value = 3.0
    nt.links.new(tc.outputs["Object"], noise.inputs["Vector"])

    ramp = _node(nt, "ShaderNodeValToRGB")
    wn = warna_noda or tuple(c * (1.0 - noda * 2.2) for c in warna)
    e = ramp.color_ramp.elements
    e[0].position, e[0].color = 0.36, (*wn, 1)
    e[1].position, e[1].color = 0.50, (*warna, 1)
    nt.links.new(noise.outputs["Fac"], ramp.inputs["Fac"])
    warna_out = ramp.outputs["Color"]

    if hantu:                                   # pucat kebiruan
        mix = _node(nt, "ShaderNodeMix", data_type="RGBA")
        gelap = max(warna) < 0.03               # mata/mulut tetap gelap
        mix.inputs["Factor"].default_value = 0.0 if gelap else 0.78
        nt.links.new(warna_out, mix.inputs["A"])
        mix.inputs["B"].default_value = (0.52, 0.72, 0.82, 1)
        warna_out = mix.outputs["Result"]

    bmp = _node(nt, "ShaderNodeBump")
    bmp.inputs["Strength"].default_value = bump
    bmp.inputs["Distance"].default_value = 0.004
    nt.links.new(noise.outputs["Fac"], bmp.inputs["Height"])
    nt.links.new(bmp.outputs["Normal"], bsdf.inputs["Normal"])

    nt.links.new(warna_out, bsdf.inputs["Base Color"])
    nt.links.new(warna_out, bsdf.inputs["Emission Color"])
    bsdf.inputs["Emission Strength"].default_value = (
        0.0 if logam else (0.55 if hantu else emisi))
    bsdf.inputs["Roughness"].default_value = 0.45 if logam else 0.95
    bsdf.inputs["Metallic"].default_value = logam
    bsdf.inputs["Specular IOR Level"].default_value = 0.08

    if not hantu:
        nt.links.new(bsdf.outputs[0], out.inputs["Surface"])
        return m

    # ---- HANTU: hanya LAPISAN PERTAMA yang terlihat (alpha rata, tanpa
    # bagian dalam tembus-tembus). Garis tepi samar dibuat di shader.
    lp = _node(nt, "ShaderNodeLightPath")
    lw = _node(nt, "ShaderNodeLayerWeight")
    lw.inputs["Blend"].default_value = 0.5
    tepi = _math(nt, "GREATER_THAN", lw.outputs["Facing"], 0.80)
    garis = _node(nt, "ShaderNodeEmission")
    garis.inputs["Color"].default_value = (0.004, 0.008, 0.012, 1)
    isi = _node(nt, "ShaderNodeMixShader")
    nt.links.new(tepi, isi.inputs["Fac"])
    nt.links.new(bsdf.outputs[0], isi.inputs[1])
    nt.links.new(garis.outputs[0], isi.inputs[2])

    if max(warna) < 0.03:                       # mata gelap lebih pekat
        alpha = min(1.0, alpha * 2.4)
    pertama = _math(nt, "LESS_THAN", lp.outputs["Transparent Depth"], 0.5)
    kamera = _math(nt, "MULTIPLY", pertama, lp.outputs["Is Camera Ray"])
    tampak = _math(nt, "MAXIMUM", alpha,
                   _math(nt, "MULTIPLY", tepi, min(1.0, alpha * 2.0)))
    fac = _math(nt, "MULTIPLY", kamera, tampak)
    tr = _node(nt, "ShaderNodeBsdfTransparent")
    akhir = _node(nt, "ShaderNodeMixShader")
    nt.links.new(fac, akhir.inputs["Fac"])
    nt.links.new(tr.outputs[0], akhir.inputs[1])
    nt.links.new(isi.outputs[0], akhir.inputs[2])
    nt.links.new(akhir.outputs[0], out.inputs["Surface"])
    return m


def mat_garis():
    """Inverted hull yang benar di Cycles (tidak jadi siluet hitam)."""
    if "BIMA_Garis" in bpy.data.materials:
        return bpy.data.materials["BIMA_Garis"]
    m = bpy.data.materials.new("BIMA_Garis")
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    out = _node(nt, "ShaderNodeOutputMaterial")
    lp = _node(nt, "ShaderNodeLightPath")
    geo = _node(nt, "ShaderNodeNewGeometry")
    depan = _math(nt, "SUBTRACT", 1.0, geo.outputs["Backfacing"])
    fac = _math(nt, "MULTIPLY", lp.outputs["Is Camera Ray"], depan)
    tr = _node(nt, "ShaderNodeBsdfTransparent")
    em = _node(nt, "ShaderNodeEmission")
    em.inputs["Color"].default_value = (0.006, 0.004, 0.003, 1)
    mx = _node(nt, "ShaderNodeMixShader")
    nt.links.new(fac, mx.inputs["Fac"])
    nt.links.new(tr.outputs[0], mx.inputs[1])
    nt.links.new(em.outputs[0], mx.inputs[2])
    nt.links.new(mx.outputs[0], out.inputs["Surface"])
    return m


def mat_cahaya(nama, warna, kuat, alpha=1.0):
    """Emissive kecil (kilau mata, air mata) untuk Bloom."""
    m = mat_kartun(nama, warna, alpha, noda=0.0, bump=0.0, emisi=kuat)
    if alpha >= 0.999:
        m.node_tree.nodes["Principled BSDF"].inputs["Emission Strength"].default_value = kuat
    return m


def buat_palet(alpha):
    k = lambda n, w, **kw: mat_kartun(n, w, alpha, **kw)
    return {
        "alpha": alpha,
        "kulit":  k("Kulit", (0.50, 0.245, 0.120), noda=0.06, bump=0.12, skala=22),
        "rambut": k("Rambut", (0.016, 0.010, 0.008), noda=0.15, bump=0.8, skala=90),
        "baju":   k("Baju", (0.52, 0.44, 0.27), noda=0.19, bump=0.45, skala=17),
        "kerah":  k("Kerah", (0.36, 0.29, 0.17), noda=0.18, bump=0.4, skala=25),
        "tambal": k("Tambalan", (0.17, 0.23, 0.22), noda=0.15, bump=0.5, skala=60),
        "celana": k("Celana", (0.115, 0.058, 0.032), noda=0.20, bump=0.5, skala=24),
        "sandal": k("Sandal", (0.020, 0.115, 0.075), noda=0.14, skala=45),
        "tali":   k("Tali", (0.30, 0.030, 0.018), noda=0.12),
        "putih":  k("PutihMata", (0.82, 0.80, 0.74), noda=0.01, bump=0.0, emisi=0.2),
        "gelap":  k("Gelap", (0.006, 0.004, 0.004), noda=0.0, bump=0.0, emisi=0.0),
        "mulut":  k("RonggaMulut", (0.028, 0.004, 0.004), noda=0.0, bump=0.0, emisi=0.0),
        "alis":   k("Alis", (0.020, 0.012, 0.008), noda=0.0, bump=0.0, emisi=0.0),
        "logam":  k("Karat", (0.42, 0.40, 0.36), logam=0.75, bump=1.0, skala=120,
                    warna_noda=(0.24, 0.060, 0.010)),
        "pelat":  k("Pelat", (0.52, 0.47, 0.36), logam=0.35, bump=0.5, skala=70,
                    warna_noda=(0.33, 0.12, 0.025)),
        "kilau":  mat_cahaya("Kilau", (1.0, 0.97, 0.90), 3.5, alpha),
        "air":    mat_cahaya("AirMata", (0.40, 0.72, 0.95), 1.6, alpha),
    }


# =====================================================================
# GEOMETRI
# =====================================================================
def _objek(koleksi, nama, verts, faces, induk=None, mats=(), idx=None,
           garis=0.0, halus=True):
    me = bpy.data.meshes.new(nama)
    me.from_pydata([tuple(v) for v in verts], [], faces)
    me.validate()
    bm = bmesh.new()
    bm.from_mesh(me)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(me)
    bm.free()
    for m in mats:
        me.materials.append(m)
    for i, p in enumerate(me.polygons):
        p.use_smooth = halus
        if idx:
            p.material_index = idx[i]
    o = bpy.data.objects.new(nama, me)
    koleksi.objects.link(o)
    if induk:
        o.parent = induk
    if garis > 0:
        _beri_garis(o, garis)
    return o


def _beri_garis(o, tebal):
    n = len(o.data.materials)
    o.data.materials.append(mat_garis())
    s = o.modifiers.new("Garis", "SOLIDIFY")
    s.thickness = tebal
    s.offset = 1.0
    s.use_flip_normals = True
    s.use_rim = False
    s.material_offset = n
    s.material_offset_rim = n


def lathe(kol, nama, profil, mat, induk=None, seg=24, garis=GARIS, lok=(0, 0, 0)):
    """profil = [(z, rx, ry), ...]; kedua ujung ditutup."""
    profil = sorted(profil, key=lambda p: p[0])
    V, F = [], []
    for z, rx, ry in profil:
        for i in range(seg):
            a = 2 * math.pi * i / seg
            V.append((rx * math.cos(a), ry * math.sin(a), z))
    for k in range(len(profil) - 1):
        for i in range(seg):
            a, b = k * seg + i, k * seg + (i + 1) % seg
            F.append((a, b, b + seg, a + seg))
    F.append(tuple(range(seg))[::-1])
    F.append(tuple(range((len(profil) - 1) * seg, len(profil) * seg)))
    o = _objek(kol, nama, V, F, induk, (mat,), garis=garis)
    o.location = lok
    return o


def kapsul(kol, nama, r0, r1, panjang, mat, induk, seg=18, garis=GARIS):
    """Kapsul dari z=0 (radius r0) ke z=-panjang (radius r1); ujung membulat."""
    prof = []
    for a in (80, 55, 30, 0):
        a = math.radians(a)
        prof.append((r0 * math.sin(a), r0 * math.cos(a), r0 * math.cos(a)))
        prof.append((-panjang - r1 * math.sin(a), r1 * math.cos(a), r1 * math.cos(a)))
    return lathe(kol, nama, prof, mat, induk, seg, garis)


def bola(kol, nama, skala, mat, induk, lok, seg=20, garis=0.0, rot=None):
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=seg, v_segments=max(8, seg // 2), radius=1.0)
    V = [(v.co.x * skala[0], v.co.y * skala[1], v.co.z * skala[2]) for v in bm.verts]
    bm.verts.index_update()
    F = [tuple(v.index for v in f.verts) for f in bm.faces]
    bm.free()
    o = _objek(kol, nama, V, F, induk, (mat,), garis=garis)
    o.location = lok
    if rot:
        o.rotation_mode = "QUATERNION"
        o.rotation_quaternion = rot
    return o


def pipa(kol, nama, titik, radius, mat, induk, seg=8, tutup=True, garis=0.0):
    """Tabung mengikuti daftar titik (alis, tali sandal, kelopak, gelang)."""
    pts = [Vector(p) for p in titik]
    V, F = [], []
    n_sebelum = None
    N = len(pts)
    for k, p in enumerate(pts):
        maju = pts[min(k + 1, N - 1)] - pts[max(k - 1, 0)]
        if not tutup:
            maju = pts[(k + 1) % N] - pts[(k - 1) % N]
        maju.normalize()
        if n_sebelum is None:
            ref = Vector((0, 0, 1)) if abs(maju.z) < 0.9 else Vector((1, 0, 0))
            n = maju.cross(ref).normalized()
        else:
            n = (n_sebelum - maju * n_sebelum.dot(maju)).normalized()
        n_sebelum = n
        b = maju.cross(n)
        r = radius[k] if isinstance(radius, (list, tuple)) else radius
        for i in range(seg):
            a = 2 * math.pi * i / seg
            V.append(p + (n * math.cos(a) + b * math.sin(a)) * r)
    for k in range(N - 1 if tutup else N):
        for i in range(seg):
            a, c = k * seg, ((k + 1) % N) * seg
            F.append((a + i, a + (i + 1) % seg, c + (i + 1) % seg, c + i))
    if tutup:
        F.append(tuple(range(seg))[::-1])
        F.append(tuple(range((N - 1) * seg, N * seg)))
    return _objek(kol, nama, V, F, induk, (mat,), garis=garis)


def sendi(kol, nama, peran, induk, lok):
    e = bpy.data.objects.new(nama, None)
    e.empty_display_size = 0.02
    e.parent = induk
    e.location = lok
    e.rotation_mode = "QUATERNION"
    e["peran"] = peran
    kol.objects.link(e)
    return e


# =====================================================================
# KEPALA & WAJAH
# =====================================================================
def arah(az, el):
    """az: derajat ke arah +X (kiri karakter) dari depan; el: derajat ke atas."""
    a, e = math.radians(az), math.radians(el)
    return Vector((math.sin(a) * math.cos(e), -math.cos(a) * math.cos(e), math.sin(e)))


def di_kepala(az, el, angkat=0.0):
    return Vector((0, 0, PUSAT_KEPALA)) + arah(az, el) * (R_KEPALA + angkat)


def _mulut_titik(lebar, tinggi, lengkung, seg):
    """Vertex kepala utk satu bentuk mulut. lengkung<0 = sudut turun (sedih)."""
    m = ARAH_MULUT
    kanan = Vector((1, 0, 0))
    atas = kanan.cross(m).normalized()
    if atas.z < 0:
        atas = -atas
    pusat = Vector((0, 0, PUSAT_KEPALA))
    bibir = []
    for i in range(seg):
        a = 2 * math.pi * i / seg
        u = math.cos(a)
        x = lebar * u
        y = tinggi * math.sin(a) + lengkung * u * u
        bibir.append((m + kanan * (x / R_KEPALA) + atas * (y / R_KEPALA)).normalized())
    V = []
    for t in (0, .012, .03, .055, .09, .13, .18, .24, .31, .39, .47, .55,
              .64, .73, .82, .91):
        bobot = max(0.0, 1.0 - t / 0.31)        # 1 = ikut bibir, 0 = bola rata
        for i, d in enumerate(bibir):
            a = 2 * math.pi * i / seg
            th = d.angle(m) + (math.pi - d.angle(m)) * t
            rata = m * math.cos(th) + (kanan * math.cos(a) + atas * math.sin(a)) * math.sin(th)
            q = rata.lerp(d.slerp(-m, t), bobot).normalized()
            V.append(pusat + q * R_KEPALA)
    V.append(pusat - m * R_KEPALA)
    n_luar = len(V)
    # rongga mulut (berlubang ke dalam, TANPA gigi & lidah)
    buka = min(1.0, tinggi / 0.020)
    for dalam, kecil in ((0.012, 0.93), (0.030, 0.70), (0.042, 0.35)):
        for d in bibir:
            q = m.lerp(d, kecil).normalized()
            V.append(pusat + q * (R_KEPALA - dalam * (0.25 + 0.75 * buka)))
    V.append(pusat + m * (R_KEPALA - 0.045 * (0.25 + 0.75 * buka)))
    return V, n_luar


BENTUK_MULUT = {            # (setengah lebar, setengah tinggi, lengkung)
    "Basis":  (0.030, 0.019, -0.004),
    "tutup":  (0.030, 0.0022, -0.004),
    "nangis": (0.047, 0.029, -0.020),
    "samar":  (0.016, 0.009, 0.000),
}


def buat_kepala(kol, pre, leher, P):
    seg = 40
    V, n_luar = _mulut_titik(*BENTUK_MULUT["Basis"], seg)
    F, idx = [], []

    def cincin(a, b, mi):
        for i in range(seg):
            F.append((a + i, a + (i + 1) % seg, b + (i + 1) % seg, b + i))
            idx.append(mi)

    n_ring = (n_luar - 1) // seg
    for k in range(n_ring - 1):
        cincin(k * seg, (k + 1) * seg, 0)
    akhir = (n_ring - 1) * seg
    for i in range(seg):
        F.append((akhir + i, akhir + (i + 1) % seg, n_luar - 1))
        idx.append(0)
    cincin(0, n_luar, 1)
    cincin(n_luar, n_luar + seg, 1)
    cincin(n_luar + seg, n_luar + 2 * seg, 1)
    for i in range(seg):
        a = n_luar + 2 * seg
        F.append((a + i, a + (i + 1) % seg, len(V) - 1))
        idx.append(1)
    o = _objek(kol, pre + "Kepala", V, F, leher, (P["kulit"], P["mulut"]), idx)
    _beri_garis(o, GARIS)
    o["peran"] = "kepala"
    o.shape_key_add(name="Basis", from_mix=False)
    for nama, par in BENTUK_MULUT.items():
        if nama == "Basis":
            continue
        sk = o.shape_key_add(name=nama, from_mix=False)
        for i, co in enumerate(_mulut_titik(*par, seg)[0]):
            sk.data[i].co = co
    return o


def buat_rambut(kol, pre, leher, P):
    """Potongan mangkok / poni 90-an."""
    seg, ring = 48, 16
    pusat = Vector((0, 0, PUSAT_KEPALA))
    V, F = [], []
    for i in range(seg):
        az = 360.0 * i / seg
        a = abs(az if az <= 180 else az - 360)          # 0 = depan
        if a < 55:
            batas = 29 + 3.5 * math.sin(az * 0.21) - (3.5 if i % 4 == 0 else 0)
        elif a < 100:
            batas = 29 - (a - 55) / 45 * 19
        else:
            batas = 10 - (a - 100) / 80 * 36
        for k in range(ring):
            t = k / ring
            el = batas + (90 - batas) * t
            r = R_KEPALA + 0.006 + 0.012 * min(1.0, t * 3)
            V.append(pusat + arah(az, el) * r)
    for i in range(seg):
        j = (i + 1) % seg
        for k in range(ring - 1):
            F.append((i * ring + k, j * ring + k, j * ring + k + 1, i * ring + k + 1))
    atas = len(V)
    V.append(pusat + Vector((0, 0, R_KEPALA + 0.020)))
    for i in range(seg):
        F.append((i * ring + ring - 1, ((i + 1) % seg) * ring + ring - 1, atas))
    o = _objek(kol, pre + "Rambut", V, F, leher, (P["rambut"],), garis=GARIS)
    o["tanpa_bayangan"] = True
    # pusaran kecil mencuat
    pipa(kol, pre + "Jambul",
         [pusat + Vector((0, 0.01, R_KEPALA + 0.012)),
          pusat + Vector((0.012, 0.0, R_KEPALA + 0.034)),
          pusat + Vector((0.034, -0.008, R_KEPALA + 0.038))],
         [0.012, 0.008, 0.002], P["rambut"], leher, garis=0.002)
    return o


def _cakram(kol, nama, az, el, rx, rz, tebal, angkat, mat, induk, garis=0.0):
    n = arah(az, el)
    q = Vector((0, -1, 0)).rotation_difference(n)
    return bola(kol, nama, (rx, tebal, rz), mat, induk,
                di_kepala(az, el, angkat), garis=garis, rot=q)


def buat_wajah(kol, pre, leher, P, hantu):
    def tandai(o, grup):
        o["wajah"] = grup
        return o

    for s, sisi in ((1, "L"), (-1, "R")):
        az = 23 * s
        # telinga
        bola(kol, pre + "Telinga_" + sisi, (0.026, 0.034, 0.047), P["kulit"], leher,
             di_kepala(88 * s, -5, 0.006), garis=GARIS)
        if hantu:
            tandai(_cakram(kol, pre + "Lekuk_" + sisi, az, 0, 0.047, 0.052,
                           0.005, -0.001, P["gelap"], leher), "buka")
            tandai(_cakram(kol, pre + "TitikMata_" + sisi, az, -1, 0.005, 0.005,
                           0.003, 0.006, P["kilau"], leher), "buka")
        else:
            tandai(_cakram(kol, pre + "Mata_" + sisi, az, 0, 0.041, 0.045,
                           0.008, -0.001, P["putih"], leher, 0.0026), "buka")
            tandai(_cakram(kol, pre + "Iris_" + sisi, az - 1.0 * s, -1.5, 0.024, 0.029,
                           0.005, 0.0075, P["gelap"], leher), "buka")
            tandai(_cakram(kol, pre + "Kilau_" + sisi, az - 3.0 * s, 2.0, 0.0075, 0.0085,
                           0.003, 0.0128, P["kilau"], leher), "buka")
            tandai(_cakram(kol, pre + "Kilau2_" + sisi, az + 1.0 * s, -5.0, 0.0038, 0.0038,
                           0.002, 0.0128, P["kilau"], leher), "buka")
            # mata terpejam kuat saat menangis
            tandai(pipa(kol, pre + "Pejam_" + sisi,
                        [di_kepala(az + d, e, 0.004) for d, e in
                         ((-11, -4), (-5, 0), (0, 1.5), (5, 0), (11, -4))],
                        [0.0025, 0.0055, 0.006, 0.0055, 0.0025],
                        P["gelap"], leher), "pejam")
        # alis sedih: ujung dalam naik
        alis = pipa(kol, pre + "Alis_" + sisi,
             [di_kepala(s * a, e, 0.004) for a, e in
              ((11, 18.5), (18, 17.5), (26, 15.5), (33, 12.5))],
             [0.0062, 0.0062, 0.005, 0.003], P["alis"], leher)
        alis["tanpa_bayangan"] = True
        if hantu:                       # wajah samar: tanpa alis tegas
            alis["wajah"] = "tidak_tampil"
        if not hantu:
            # air mata: aliran + tetes
            jalur = ((27, -13), (29, -18), (30.5, -24), (31, -30), (31, -35))
            tandai(pipa(kol, pre + "Aliran_" + sisi,
                        [di_kepala(s * a, e, 0.0015) for a, e in jalur],
                        [0.002, 0.0034, 0.004, 0.0045, 0.005], P["air"], leher), "air")
            tandai(bola(kol, pre + "Tetes_" + sisi, (0.0095, 0.008, 0.013), P["air"], leher,
                        di_kepala(31 * s, -37, 0.006), garis=0.0018), "air")
    bola(kol, pre + "Hidung", (0.017, 0.016, 0.013), P["kulit"], leher,
         di_kepala(0, -13, 0.003), garis=0.0022)["tanpa_bayangan"] = True


# =====================================================================
# TANGAN, KAKI, BADAN
# =====================================================================
def buat_tangan(kol, pre, sisi, s, induk, mat, k=1.0, garis=0.0027):
    """Jari menuju -Z, telapak menghadap -s*X, ibu jari di depan (-Y)."""
    w = sendi(kol, pre + "Pergelangan_" + sisi, "pergelangan_" + sisi, induk,
              (0, 0, -L_BAWAH * k))
    bola(kol, pre + "Telapak_" + sisi, (0.020 * k, 0.040 * k, 0.038 * k), mat, w,
         (0, 0, -0.033 * k), garis=garis)
    for i, (y, p) in enumerate(((-0.028, 0.040), (-0.0095, 0.046),
                                (0.0095, 0.043), (0.028, 0.034))):
        j1 = sendi(kol, f"{pre}Jari{i}a_{sisi}", f"jari{i}a_{sisi}", w, (0, y * k, -0.056 * k))
        kapsul(kol, f"{pre}Ruas{i}a_{sisi}", 0.0095 * k, 0.009 * k, p * 0.58 * k,
               mat, j1, 12, garis)
        j2 = sendi(kol, f"{pre}Jari{i}b_{sisi}", f"jari{i}b_{sisi}", j1, (0, 0, -p * 0.58 * k))
        kapsul(kol, f"{pre}Ruas{i}b_{sisi}", 0.009 * k, 0.0082 * k, p * 0.45 * k,
               mat, j2, 12, garis)
    t1 = sendi(kol, pre + "Jempol_a_" + sisi, "jempola_" + sisi, w,
               (-0.006 * s * k, -0.034 * k, -0.022 * k))
    kapsul(kol, pre + "Jempol1_" + sisi, 0.0115 * k, 0.0105 * k, 0.026 * k, mat, t1, 12, garis)
    t2 = sendi(kol, pre + "Jempol_b_" + sisi, "jempolb_" + sisi, t1, (0, 0, -0.026 * k))
    kapsul(kol, pre + "Jempol2_" + sisi, 0.0105 * k, 0.009 * k, 0.020 * k, mat, t2, 12, garis)
    return w


def tekuk_jari(J, sisi, kepal, jempol=None, telunjuk=None):
    """kepal 0..1. telunjuk=0 membuat telunjuk tetap lurus."""
    s = 1 if sisi == "L" else -1
    for i in range(4):
        c = telunjuk if (i == 0 and telunjuk is not None) else kepal
        J[f"jari{i}a_{sisi}"].rotation_quaternion = Quaternion((0, 1, 0), s * c * math.radians(80))
        J[f"jari{i}b_{sisi}"].rotation_quaternion = Quaternion((0, 1, 0), s * c * math.radians(92))
    jp = kepal if jempol is None else jempol
    dasar = Quaternion((1, 0, 0), math.radians(-38 + 14 * jp))
    J["jempola_" + sisi].rotation_quaternion = (
        Quaternion((0, 1, 0), s * jp * math.radians(48)) @ dasar)
    J["jempolb_" + sisi].rotation_quaternion = Quaternion((0, 1, 0), s * jp * math.radians(55))


def buat_kaki(kol, pre, sisi, s, root, P):
    pangkal = sendi(kol, pre + "Pangkal_" + sisi, "pangkal_" + sisi, root, (0.066 * s, 0, 0.405))
    kapsul(kol, pre + "Paha_" + sisi, 0.047, 0.039, 0.170, P["kulit"], pangkal)
    lathe(kol, pre + "PipaCelana_" + sisi,
          [(0.035, 0.056, 0.064), (-0.02, 0.063, 0.067), (-0.085, 0.060, 0.062),
           (-0.135, 0.057, 0.059)], P["celana"], pangkal)
    lutut = sendi(kol, pre + "Lutut_" + sisi, "lutut_" + sisi, pangkal, (0, 0, -0.170))
    kapsul(kol, pre + "Betis_" + sisi, 0.039, 0.028, 0.170, P["kulit"], lutut)
    # kaki & sandal jepit (ankle z = 0.065)
    ank = sendi(kol, pre + "Ankle_" + sisi, "ankle_" + sisi, lutut, (0, 0, -0.170))
    z0 = -0.065
    lathe(kol, pre + "Sol_" + sisi,
          [(z0, 0.049, 0.091), (z0 + 0.006, 0.054, 0.097), (z0 + 0.022, 0.054, 0.097),
           (z0 + 0.026, 0.050, 0.092)], P["sandal"], ank, 28, lok=(0, -0.034, 0))
    bola(kol, pre + "Kaki_" + sisi, (0.038, 0.066, 0.026), P["kulit"], ank,
         (0, -0.022, z0 + 0.049), garis=GARIS)
    for i, x in enumerate((-0.026, -0.007, 0.010, 0.026)):
        jempol = (x * s < -0.02)
        r = 0.0135 if jempol else 0.0105
        bola(kol, f"{pre}JariKaki{i}_{sisi}", (r, r * 1.5, r), P["kulit"], ank,
             (x, -0.093 - (0.004 if jempol else 0), z0 + 0.026 + r * 0.8), 12, garis=0.0022)
    tengah = (-0.016 * s, -0.090, z0 + 0.052)
    for dx in (-0.045, 0.045):
        pipa(kol, f"{pre}Tali_{sisi}_{dx:+.0f}",
             [(dx, -0.008, z0 + 0.028), (dx * 0.65, -0.040, z0 + 0.074),
              (tengah[0], -0.072, z0 + 0.074), tengah,
              (tengah[0], -0.092, z0 + 0.030)], 0.0062, P["tali"], ank, garis=0.0018)


def buat_badan(kol, pre, root, P):
    pinggang = sendi(kol, pre + "Pinggang", "pinggang", root, (0, 0, 0.405))
    lathe(kol, pre + "Panggul",
          [(-0.045, 0.085, 0.060), (-0.025, 0.116, 0.079), (0.030, 0.112, 0.080),
           (0.058, 0.108, 0.078)], P["celana"], pinggang)
    badan = [(0.030, 0.127, 0.094), (0.075, 0.117, 0.087), (0.150, 0.118, 0.086),
             (0.215, 0.127, 0.084), (0.250, 0.112, 0.076), (0.275, 0.070, 0.058),
             (0.288, 0.046, 0.043)]
    lathe(kol, pre + "Baju", badan, P["baju"], pinggang, 32)
    kapsul(kol, pre + "Leher", 0.040, 0.040, 0.060, P["kulit"], pinggang, garis=0.0025
           ).location.z = 0.340

    def depan(x, z, angkat=0.003):
        for (z0, a0, b0), (z1, a1, b1) in zip(badan, badan[1:]):
            if z0 <= z <= z1:
                t = (z - z0) / (z1 - z0)
                rx, ry = a0 + (a1 - a0) * t, b0 + (b1 - b0) * t
                return (x, -ry * math.sqrt(max(0.0, 1 - (x / rx) ** 2)) - angkat, z)
        return (x, -badan[0][2] - angkat, z)

    pipa(kol, pre + "Belah", [depan(0.004, z) for z in (0.05, 0.10, 0.16, 0.22, 0.262)],
         0.0022, P["kerah"], pinggang)
    for i, z in enumerate((0.085, 0.145, 0.205)):
        bola(kol, f"{pre}Kancing{i}", (0.0085, 0.004, 0.0085), P["sandal"], pinggang,
             depan(-0.008, z, 0.005), 12, garis=0.0016)
    for s in (1, -1):                                   # kerah lancip
        V = [depan(0.004 * s, 0.265, 0.008), depan(0.040 * s, 0.284, 0.008),
             depan(0.072 * s, 0.243, 0.010), depan(0.034 * s, 0.228, 0.010)]
        _objek(kol, f"{pre}Kerah{s:+d}", V, [(0, 1, 2, 3)], pinggang, (P["kerah"],),
               halus=False)
        pipa(kol, f"{pre}KerahGaris{s:+d}", V, 0.0022, P["gelap"], pinggang, 6, tutup=False)
    # tambalan + jahitan
    sudut = [(-0.084, 0.082), (-0.038, 0.088), (-0.042, 0.135), (-0.088, 0.128)]
    V = [depan(x, z, 0.004) for x, z in sudut]
    _objek(kol, pre + "Tambal", V, [(0, 1, 2, 3)], pinggang, (P["tambal"],), halus=False)
    for i in range(4):
        a, b = Vector(V[i]), Vector(V[(i + 1) % 4])
        for t in (0.22, 0.55, 0.85):
            p = a.lerp(b, t)
            d = (b - a).normalized().cross(Vector((0, 1, 0))) * 0.008
            pipa(kol, f"{pre}Jahit{i}_{int(t * 100)}",
                 [p - d + Vector((0, -0.002, 0)), p + d + Vector((0, -0.002, 0))],
                 0.0016, P["gelap"], pinggang, 5)
    return pinggang


def buat_gelang(kol, pre, pergelangan, P):
    """Gelang logam berkarat + pelat nama BIMA di pergelangan KIRI (+X)."""
    z, r = 0.014, 0.0285
    pipa(kol, pre + "Gelang",
         [(r * math.cos(a), r * math.sin(a), z) for a in
          (2 * math.pi * i / 32 for i in range(32))],
         0.0058, P["logam"], pergelangan, 10, tutup=False, garis=0.0016)
    # pelat menghadap luar-depan agar terbaca saat lengan turun
    q = Quaternion((0, 0, 1), math.radians(50))      # -Y -> ke arah +X
    jangkar = sendi(kol, pre + "PelatNama", "pelat", pergelangan,
                    q @ Vector((0, -(r + 0.008), z)))
    jangkar.rotation_quaternion = q
    w, h, t = 0.040, 0.0165, 0.004
    V = [(x, y, zz) for x in (-w, w) for y in (-t, t) for zz in (-h, h)]
    F = [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)]
    pelat = _objek(kol, pre + "Pelat", V, F, jangkar, (P["pelat"],), garis=0.0022, halus=False)
    bv = pelat.modifiers.new("Bevel", "BEVEL")
    bv.width, bv.segments = 0.003, 2
    pelat.modifiers.move(len(pelat.modifiers) - 1, 0)
    cu = bpy.data.curves.new(pre + "TeksCurve", "FONT")
    cu.body = "BIMA"
    cu.align_x, cu.align_y = "CENTER", "CENTER"
    cu.size = 0.0285
    cu.offset = 0.00055
    tmp = bpy.data.objects.new("tmp_teks", cu)
    kol.objects.link(tmp)
    dg = bpy.context.evaluated_depsgraph_get()
    me = bpy.data.meshes.new_from_object(tmp.evaluated_get(dg))
    bpy.data.objects.remove(tmp)
    bpy.data.curves.remove(cu)
    me.materials.append(P["gelap"])
    teks = bpy.data.objects.new(pre + "TeksBIMA", me)
    kol.objects.link(teks)
    teks.parent = jangkar
    teks.location = (0, -(t + 0.0008), 0)
    teks.rotation_euler = (math.radians(90), 0, 0)


def kontak_ao(kol, pre, root, alpha):
    """AO kontak: bayangan lembut di bawah telapak (tidak terlihat melayang)."""
    nama = f"BIMA_AOKontak_{int(alpha * 100)}"
    m = bpy.data.materials.get(nama)
    if not m:
        m = bpy.data.materials.new(nama)
        m.use_nodes = True
        nt = m.node_tree
        nt.nodes.clear()
        out = _node(nt, "ShaderNodeOutputMaterial")
        tc = _node(nt, "ShaderNodeTexCoord")
        jarak = _node(nt, "ShaderNodeVectorMath", operation="LENGTH")
        nt.links.new(tc.outputs["Object"], jarak.inputs[0])
        f = _math(nt, "SUBTRACT", 1.0, jarak.outputs["Value"])
        f = _math(nt, "MAXIMUM", f, 0.0)
        f = _math(nt, "MULTIPLY", f, 1.15 * (0.75 if alpha >= 0.999 else 0.35))
        lp = _node(nt, "ShaderNodeLightPath")
        f = _math(nt, "MULTIPLY", f, lp.outputs["Is Camera Ray"])
        tr = _node(nt, "ShaderNodeBsdfTransparent")
        em = _node(nt, "ShaderNodeEmission")
        em.inputs["Color"].default_value = (0.012, 0.007, 0.004, 1)
        mx = _node(nt, "ShaderNodeMixShader")
        nt.links.new(f, mx.inputs["Fac"])
        nt.links.new(tr.outputs[0], mx.inputs[1])
        nt.links.new(em.outputs[0], mx.inputs[2])
        nt.links.new(mx.outputs[0], out.inputs["Surface"])
    V = [(math.cos(2 * math.pi * i / 32), math.sin(2 * math.pi * i / 32), 0) for i in range(32)]
    o = _objek(kol, pre + "AOKontak", V, [tuple(range(32))], root, (m,), halus=False)
    o.scale = (0.21, 0.165, 1)
    o.location = (0, -0.025, 0.0015)


# =====================================================================
# POSE (IK dua tulang, siku dikunci 0 .. -100 derajat)
# =====================================================================
def sendi_dari(root):
    return {o["peran"]: o for o in root.children_recursive if "peran" in o}


def _frame(a, b):
    a = a.normalized()
    b = (b - a * a.dot(b)).normalized()
    return Matrix((a, b, a.cross(b))).transposed()


def _rot_dunia(o):
    bpy.context.view_layer.update()
    return o.matrix_world.to_quaternion()


def lengan(root, J, sisi, target, siku_ke):
    """target = titik pusat telapak (ruang root). siku_ke = arah siku menonjol.
    Siku hanya memutar sumbu X lokal, sudut antara 0 dan -100 derajat."""
    bahu, siku = J["bahu_" + sisi], J["siku_" + sisi]
    bpy.context.view_layer.update()
    ke_dunia = root.matrix_world
    S = ke_dunia.inverted() @ bahu.matrix_world.translation
    v = Vector(target) - S
    a, b = L_ATAS, L_BAWAH + L_TELAPAK
    d_min = math.sqrt(a * a + b * b + 2 * a * b * math.cos(SIKU_MAKS))
    d = min(max(v.length, d_min), a + b - 1e-5)
    tekuk = math.acos(max(-1, min(1, (d * d - a * a - b * b) / (2 * a * b))))
    tekuk = min(tekuk, SIKU_MAKS)
    ujung = Vector((0, -b * math.sin(tekuk), -a - b * math.cos(tekuk)))
    R = _frame(v, Vector(siku_ke)) @ _frame(ujung, Vector((0, 1, 0))).transposed()
    q_root = root.matrix_world.to_quaternion()
    q_induk = _rot_dunia(bahu.parent)
    bahu.rotation_quaternion = q_induk.inverted() @ (q_root @ R.to_quaternion())
    siku.rotation_quaternion = Quaternion((1, 0, 0), -tekuk)
    root["siku_" + sisi + "_derajat"] = -round(math.degrees(tekuk), 1)


def arah_tangan(root, J, sisi, jari, telapak):
    """Arahkan jari & telapak (ruang root). Siku tidak ikut berubah."""
    s = 1 if sisi == "L" else -1
    w = J["pergelangan_" + sisi]
    lokal = _frame(Vector((0, 0, -1)), Vector((-s, 0, 0)))
    dunia = _frame(Vector(jari), Vector(telapak))
    q = root.matrix_world.to_quaternion() @ (dunia @ lokal.transposed()).to_quaternion()
    w.rotation_quaternion = _rot_dunia(w.parent).inverted() @ q


def _lengan_santai(root, J, sisi):
    s = 1 if sisi == "L" else -1
    lengan(root, J, sisi, (0.205 * s, -0.035, 0.285), (s * 0.3, 1, 0))
    arah_tangan(root, J, sisi, (0.10 * s, -0.08, -1), (-s, 0, 0))
    tekuk_jari(J, sisi, 0.18)


def _wajah(root, mata="buka", air=False, mulut=None):
    for o in root.children_recursive:
        g = o.get("wajah")
        if g:
            tampil = (g == mata) or (g == "air" and air)
            o.hide_viewport = o.hide_render = not tampil
    if mulut is not None:
        kepala = sendi_dari(root)["kepala"]
        for kb in kepala.data.shape_keys.key_blocks[1:]:
            kb.value = 1.0 if kb.name == mulut else 0.0


def atur_pose(root, pose="berdiri"):
    """berdiri | menggenggam | menunjuk | menangis | bicara"""
    J = sendi_dari(root)
    hantu = root.get("alpha", 1.0) < 0.999
    leher = J["leher"]
    leher.rotation_quaternion = Quaternion()
    for sisi in "LR":
        _lengan_santai(root, J, sisi)

    if pose == "berdiri":
        _wajah(root, mulut="samar" if hantu else "tutup")

    elif pose == "menggenggam":
        # tangan kanan naik ke tangan ayah, tangan kiri mengusap mata
        leher.rotation_quaternion = (Quaternion((1, 0, 0), math.radians(5)) @
                                     Quaternion((0, 1, 0), math.radians(-6)))
        titik = Vector((-0.385, -0.060, 0.565))
        lengan(root, J, "R", titik, (0.0, 0.6, -1))
        arah_tangan(root, J, "R", (-1, -0.05, 0.12), (-0.05, -0.1, 1))
        tekuk_jari(J, "R", 0.62, jempol=0.55)
        lengan(root, J, "L", (0.150, -0.275, 0.825), (1, 0.1, -0.7))
        arah_tangan(root, J, "L", (-0.62, 0.02, 0.62), (-0.25, 1, -0.1))
        tekuk_jari(J, "L", 0.82, jempol=0.6)
        root["titik_genggam"] = list(titik)
        _wajah(root, air=not hantu, mulut="nangis")

    elif pose == "menunjuk":
        lengan(root, J, "R", (-0.400, -0.150, 0.610), (-0.3, 0.4, -1))
        arah_tangan(root, J, "R", (-0.85, -0.52, 0.06), (0.1, -0.15, -1))
        tekuk_jari(J, "R", 1.0, telunjuk=0.0)
        _wajah(root, mulut="samar" if hantu else "tutup")

    elif pose == "menangis":
        leher.rotation_quaternion = Quaternion((1, 0, 0), math.radians(7))
        for sisi, s in (("L", 1), ("R", -1)):
            lengan(root, J, sisi, (0.140 * s, -0.285, 0.835), (s, 0.1, -0.6))
            arah_tangan(root, J, sisi, (-0.55 * s, 0.02, 0.75), (-0.1 * s, 1, 0))
            tekuk_jari(J, sisi, 0.80, jempol=0.6)
        _wajah(root, mata="buka" if hantu else "pejam", air=not hantu, mulut="nangis")

    elif pose == "bicara":
        lengan(root, J, "R", (-0.215, -0.210, 0.500), (-0.6, 0.6, -0.5))
        arah_tangan(root, J, "R", (-0.2, -1, 0.25), (0, 0, 1))
        tekuk_jari(J, "R", 0.15)
        _wajah(root, mulut=None)
        animasi_bicara(root)

    else:
        raise ValueError("Pose tidak dikenal: " + pose)
    root["pose"] = pose
    bpy.context.view_layer.update()
    return root


def animasi_bicara(root, awal=1, akhir=48, langkah=3, seed=7):
    """Keyframe mulut buka-tutup (lipsync sederhana)."""
    kb = sendi_dari(root)["kepala"].data.shape_keys.key_blocks
    rnd = random.Random(seed)
    for nama in ("nangis", "samar"):
        kb[nama].value = 0.0
    for i, f in enumerate(range(awal, akhir + 1, langkah)):
        kb["tutup"].value = rnd.uniform(0.0, 0.25) if i % 2 else rnd.uniform(0.6, 1.0)
        kb["tutup"].keyframe_insert("value", frame=f)


# =====================================================================
# FUNGSI UTAMA
# =====================================================================
def buat_bima_kecil(alpha=1.0, pose=None, lokasi=(0, 0, 0), rotasi_z=0.0, koleksi=None):
    """Kembalikan root (Empty). alpha>=0.999: Bima hidup; selain itu: hantu."""
    alpha = max(0.0, min(1.0, float(alpha)))
    hantu = alpha < 0.999
    if koleksi is None:
        koleksi = bpy.data.collections.new("BIMA_Hantu" if hantu else "BIMA_Hidup")
        bpy.context.scene.collection.children.link(koleksi)
    root = bpy.data.objects.new("BIMA_Hantu_Root" if hantu else "BIMA_Root", None)
    root.empty_display_size = 0.15
    koleksi.objects.link(root)
    root["alpha"] = alpha
    pre = root.name.replace("Root", "")
    P = buat_palet(alpha)

    pinggang = buat_badan(koleksi, pre, root, P)
    leher = sendi(koleksi, pre + "Leher_J", "leher", pinggang, (0, 0, 0.290))
    buat_kepala(koleksi, pre, leher, P)
    buat_rambut(koleksi, pre, leher, P)
    buat_wajah(koleksi, pre, leher, P, hantu)
    for s, sisi in ((1, "L"), (-1, "R")):
        bahu = sendi(koleksi, pre + "Bahu_" + sisi, "bahu_" + sisi, pinggang,
                     (0.130 * s, 0, 0.228))
        kapsul(koleksi, pre + "LenganAtas_" + sisi, 0.033, 0.027, L_ATAS, P["kulit"], bahu)
        lathe(koleksi, pre + "LenganBaju_" + sisi,
              [(0.040, 0.020, 0.020), (0.028, 0.035, 0.036), (0.000, 0.044, 0.044),
               (-0.045, 0.040, 0.040), (-0.090, 0.040, 0.040)], P["baju"], bahu)
        siku = sendi(koleksi, pre + "Siku_" + sisi, "siku_" + sisi, bahu, (0, 0, -L_ATAS))
        kapsul(koleksi, pre + "LenganBawah_" + sisi, 0.027, 0.021, L_BAWAH, P["kulit"], siku)
        buat_tangan(koleksi, pre, sisi, s, siku, P["kulit"])
        buat_kaki(koleksi, pre, sisi, s, root, P)
    buat_gelang(koleksi, pre, sendi_dari(root)["pergelangan_L"], P)
    kontak_ao(koleksi, pre, root, alpha)

    for o in root.children_recursive:
        if o.get("tanpa_bayangan") or o.get("wajah"):
            o.visible_shadow = False
    if hantu:           # hull hitam akan menutup badan transparan: buang
        for o in root.children_recursive:
            md = o.modifiers.get("Garis") if o.type == "MESH" else None
            if md:
                o.modifiers.remove(md)
    root.location = lokasi
    root.rotation_euler.z = rotasi_z
    atur_pose(root, pose or ("menunjuk" if hantu else "menggenggam"))
    return root


def tangan_ayah(root):
    """Tangan + lengan dewasa sederhana tepat di titik genggam anak."""
    J = sendi_dari(root)
    atur_pose(root, "menggenggam")
    kol = root.users_collection[0]
    P = buat_palet(root["alpha"])
    pre = root.name.replace("Root", "Ayah_")
    k = 1.45
    titik = Vector(root["titik_genggam"])
    jari = Vector((1, -0.05, -0.20)).normalized()     # jari ayah ke arah anak
    telapak = Vector((0.0, 0.1, -1)).normalized()     # menumpang di atas
    wadah = sendi(kol, pre + "Wadah", "ayah_wadah", root, (0, 0, 0))
    w = buat_tangan(kol, pre, "R", -1, wadah, P["kulit"], k, GARIS)
    q = (_frame(jari, telapak) @
         _frame(Vector((0, 0, -1)), Vector((1, 0, 0))).transposed()).to_quaternion()
    pusat = titik - telapak * 0.040
    w.location = pusat - q @ Vector((0, 0, -0.033 * k))
    w.rotation_quaternion = q
    Ja = {o["peran"]: o for o in [w] + list(w.children_recursive) if "peran" in o}
    tekuk_jari(Ja, "R", 0.55, jempol=0.6)
    lengan_dir = (-jari * 0.55 + Vector((0, 0, 0.85))).normalized()
    a = sendi(kol, pre + "LenganJ", "ayah_lengan", wadah, w.location)
    a.rotation_quaternion = Vector((0, 0, -1)).rotation_difference(lengan_dir)
    kapsul(kol, pre + "LenganBawah", 0.031, 0.045, 0.26, P["kulit"], a)
    baju = mat_kartun("BajuAyah", (0.10, 0.14, 0.20), root["alpha"], noda=0.15)
    lathe(kol, pre + "LenganBaju", [(-0.20, 0.050, 0.050), (-0.80, 0.066, 0.066)], baju, a)
    bpy.context.view_layer.update()
    return wadah


# =====================================================================
# SCENE, LAMPU, KAMERA, BLOOM
# =====================================================================
def pasang_bloom(scene):
    if hasattr(scene, "compositing_node_group"):            # Blender 5.x
        nt = bpy.data.node_groups.new("BIMA_Komposit", "CompositorNodeTree")
        scene.compositing_node_group = nt
        nt.interface.new_socket(name="Image", in_out="OUTPUT",
                                socket_type="NodeSocketColor")
        out = nt.nodes.new("NodeGroupOutput")
    else:                                                   # Blender 4.5
        scene.use_nodes = True
        nt = scene.node_tree
        nt.nodes.clear()
        out = nt.nodes.new("CompositorNodeComposite")
    rl = nt.nodes.new("CompositorNodeRLayers")
    rl.scene = scene
    g = nt.nodes.new("CompositorNodeGlare")
    if "Type" in g.inputs:
        g.inputs["Type"].default_value = "Bloom"
    else:
        g.glare_type = "BLOOM"
    for nama, nilai in (("Threshold", 1.1), ("Strength", 0.55), ("Size", 0.35)):
        if nama in g.inputs:
            g.inputs[nama].default_value = nilai
    nt.links.new(rl.outputs["Image"], g.inputs["Image"])
    nt.links.new(g.outputs["Image"], out.inputs["Image"])


def siapkan_render(scene, sampel=48):
    scene.render.engine = "CYCLES"
    scene.cycles.samples = sampel
    scene.cycles.use_denoising = True
    scene.cycles.transparent_max_bounces = 128      # wajib: garis & hantu
    scene.view_settings.view_transform = "Standard"  # BUKAN AgX/ACES
    scene.view_settings.look = "None"
    scene.render.use_compositing = True
    pasang_bloom(scene)


def siapkan_studio(scene, lebar=1400, tinggi=1200):
    """Lantai, matahari (Directional Shadow), isian, kamera ortografis."""
    w = bpy.data.worlds.new("BIMA_World")
    scene.world = w
    w.use_nodes = True
    bg = w.node_tree.nodes["Background"]
    bg.inputs["Color"].default_value = (0.36, 0.47, 0.55, 1)
    bg.inputs["Strength"].default_value = 0.55
    kol = scene.collection
    lantai = _objek(kol, "BIMA_Lantai", [(-6, -6, 0), (6, -6, 0), (6, 6, 0), (-6, 6, 0)],
                    [(0, 1, 2, 3)], None,
                    (mat_kartun("Tanah", (0.30, 0.19, 0.11), noda=0.12, bump=0.6,
                                skala=4.0, emisi=0.05),), halus=False)
    lantai.location.z = -0.001
    sun = bpy.data.lights.new("BIMA_Matahari", "SUN")
    sun.energy, sun.color, sun.angle = 2.8, (1.0, 0.86, 0.66), math.radians(2)
    o = bpy.data.objects.new("BIMA_Matahari", sun)
    o.rotation_euler = (math.radians(48), 0, math.radians(-38))
    kol.objects.link(o)
    cam = bpy.data.cameras.new("BIMA_Kamera")
    cam.type, cam.ortho_scale = "ORTHO", 1.85
    c = bpy.data.objects.new("BIMA_Kamera", cam)
    target = Vector((0.02, 0, 0.60))
    c.location = target + Vector((0.0, -4.0, 0.85))
    c.rotation_euler = (target - c.location).to_track_quat("-Z", "Y").to_euler()
    kol.objects.link(c)
    scene.camera = c
    scene.render.resolution_x, scene.render.resolution_y = lebar, tinggi


def main():
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []

    def opsi(nama):
        return argv[argv.index(nama) + 1] if nama in argv else None

    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    hidup = buat_bima_kecil(1.0, lokasi=(-0.25, 0, 0), rotasi_z=math.radians(8))
    tangan_ayah(hidup)
    buat_bima_kecil(0.30, lokasi=(0.52, 0.10, 0), rotasi_z=math.radians(-18))
    siapkan_studio(scene)
    siapkan_render(scene)
    if opsi("--blend"):
        bpy.ops.wm.save_as_mainfile(filepath=bpy.path.abspath(opsi("--blend")))
    if opsi("--render"):
        import os
        scene.render.filepath = os.path.abspath(opsi("--render"))
        bpy.ops.render.render(write_still=True)
    print("BIMA_KECIL_SELESAI")


if __name__ == "__main__":
    main()
