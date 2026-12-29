# -*- coding: utf-8 -*-
"""
DARTO MUDA - kondektur kereta Indonesia, 35 tahun, era 1990-an (Blender 4.5 / 5.x)

Pakai:
    blender -b -P darto_muda.py                          # bangun + animasi demo
    blender -b -P darto_muda.py -- --blend darto.blend   # simpan .blend
    blender -b -P darto_muda.py -- --render hasil/       # render PNG tiap pose

Dari skrip lain:
    from darto_muda import buat_darto_muda, set_pose
    root = buat_darto_muda(alpha=1.0)
    set_pose(root, "menunjuk")               # atau set_pose(root, "menunjuk", frame=40)

Pose: berdiri, genggam_anak, hantam_siap, hantam_kena, menangis, menunjuk, bicara
Karakter menghadap -Y, origin di telapak kaki, tinggi 1,65 m. Kanan karakter = -X.
"""
import math
import os
import sys

import bpy
import bmesh
from mathutils import Matrix, Vector

P = "DRTM_"

# ---------------------------------------------------------------------------
# CIRI WAJAH  (samakan angka di sini dengan versi tua supaya wajahnya identik)
# sudut dalam derajat: yaw + = ke kiri karakter, pitch + = ke atas
# ---------------------------------------------------------------------------
CIRI = {
    "mata_yaw": 19.0, "mata_pitch": -1.0, "mata_lebar": 0.050, "mata_tinggi": 0.064,
    "alis_pitch": 12.5, "alis_tebal": 0.017,
    "hidung_pitch": -13.0, "hidung_besar": 0.040,
    "mulut_pitch": -31.0, "mulut_lebar": 0.25,
    "kumis": True,
    "tahi_lalat": (24.0, -21.0),          # (yaw, pitch) atau None
    "telinga_besar": 0.072,
}

WARNA = {
    "kulit": (0.80, 0.43, 0.24), "bibir": (0.45, 0.13, 0.10), "rongga": (0.028, 0.004, 0.004),
    "rambut": (0.012, 0.010, 0.012), "hitam": (0.004, 0.004, 0.005), "putih": (0.88, 0.88, 0.84),
    "seragam": (0.018, 0.045, 0.155), "seragam_tua": (0.008, 0.020, 0.075),
    "merah": (0.45, 0.018, 0.012), "kuningan": (0.80, 0.47, 0.055), "sepatu": (0.016, 0.009, 0.007),
    "baja": (0.30, 0.34, 0.38), "lentera": (0.022, 0.095, 0.065), "kayu": (0.12, 0.045, 0.018),
    "airmata": (0.25, 0.65, 1.0), "pintu": (0.050, 0.20, 0.17), "kulit_anak": (0.82, 0.46, 0.27),
}

# proporsi (meter)
R_KEPALA = 0.34
PUSAT_KEPALA = Vector((0.0, 0.0, 1.240))
LEHER = Vector((0.0, 0.0, 0.900))
SKALA_Y = 0.94
BAHU_X, BAHU_Z = 0.205, 0.815
L_ATAS, L_BAWAH = 0.250, 0.230
SIKU_MAKS = 100.0
ARAH_MATAHARI = (math.radians(48), 0.0, math.radians(-35))

_MAT = {}
_REG = {}
_ALPHA = 1.0


# ---------------------------------------------------------------------------
# MATERIAL
# ---------------------------------------------------------------------------
def _bersihkan_nodes(nama):
    m = bpy.data.materials.new(P + nama)
    m.use_nodes = True
    m.node_tree.nodes.clear()
    return m, m.node_tree.nodes, m.node_tree.links


def mat(nama, bump=0.12, skala=55.0, isi=0.36):
    """Flat toon: diffuse (bayangan matahari) + emisi isi + noise/bump + AO kontak."""
    kunci = (nama, _ALPHA)
    if kunci in _MAT:
        return _MAT[kunci]
    m, n, l = _bersihkan_nodes("M_" + nama)
    warna = WARNA[nama]

    koord = n.new("ShaderNodeTexCoord")
    noise = n.new("ShaderNodeTexNoise")
    noise.inputs["Scale"].default_value = skala
    noise.inputs["Detail"].default_value = 3.0
    l.new(koord.outputs["Object"], noise.inputs["Vector"])

    variasi = n.new("ShaderNodeMapRange")
    variasi.inputs["From Min"].default_value = 0.3
    variasi.inputs["From Max"].default_value = 0.7
    variasi.inputs["To Min"].default_value = 0.92
    variasi.inputs["To Max"].default_value = 1.07
    l.new(noise.outputs["Fac"], variasi.inputs["Value"])

    ao = n.new("ShaderNodeAmbientOcclusion")
    ao.inputs["Distance"].default_value = 0.055
    ao.samples = 8
    ao_map = n.new("ShaderNodeMapRange")
    ao_map.inputs["From Min"].default_value = 0.25
    ao_map.inputs["From Max"].default_value = 0.95
    ao_map.inputs["To Min"].default_value = 0.55
    ao_map.inputs["To Max"].default_value = 1.0
    l.new(ao.outputs["AO"], ao_map.inputs["Value"])

    kali = n.new("ShaderNodeMath")
    kali.operation = "MULTIPLY"
    l.new(variasi.outputs["Result"], kali.inputs[0])
    l.new(ao_map.outputs["Result"], kali.inputs[1])

    col = n.new("ShaderNodeVectorMath")
    col.operation = "SCALE"
    col.inputs[0].default_value = warna
    l.new(kali.outputs[0], col.inputs["Scale"])

    bmp = n.new("ShaderNodeBump")
    bmp.inputs["Strength"].default_value = bump
    bmp.inputs["Distance"].default_value = 0.012
    l.new(noise.outputs["Fac"], bmp.inputs["Height"])

    dif = n.new("ShaderNodeBsdfDiffuse")
    l.new(col.outputs[0], dif.inputs["Color"])
    l.new(bmp.outputs["Normal"], dif.inputs["Normal"])
    emi = n.new("ShaderNodeEmission")
    emi.inputs["Strength"].default_value = isi
    l.new(col.outputs[0], emi.inputs["Color"])
    add = n.new("ShaderNodeAddShader")
    l.new(dif.outputs[0], add.inputs[0])
    l.new(emi.outputs[0], add.inputs[1])
    _keluaran(m, add.outputs[0])
    _MAT[kunci] = m
    return m


def _keluaran(m, shader):
    n, l = m.node_tree.nodes, m.node_tree.links
    out = n.new("ShaderNodeOutputMaterial")
    if _ALPHA < 0.999:
        tr = n.new("ShaderNodeBsdfTransparent")
        mix = n.new("ShaderNodeMixShader")
        mix.inputs["Fac"].default_value = _ALPHA
        l.new(tr.outputs[0], mix.inputs[1])
        l.new(shader, mix.inputs[2])
        shader = mix.outputs[0]
    l.new(shader, out.inputs["Surface"])


def mat_emisi(nama, warna, kuat):
    kunci = (nama, _ALPHA)
    if kunci not in _MAT:
        m, n, l = _bersihkan_nodes("E_" + nama)
        e = n.new("ShaderNodeEmission")
        e.inputs["Color"].default_value = (*warna, 1.0)
        e.inputs["Strength"].default_value = kuat
        _keluaran(m, e.outputs[0])
        _MAT[kunci] = m
    return _MAT[kunci]


def mat_garis():
    """Outline backface: hanya sisi belakang cangkang yang hitam, hanya untuk ray kamera."""
    if "garis" not in _MAT:
        m, n, l = _bersihkan_nodes("garis")
        geo = n.new("ShaderNodeNewGeometry")
        lp = n.new("ShaderNodeLightPath")
        fac = n.new("ShaderNodeMath")
        fac.operation = "MULTIPLY"
        l.new(geo.outputs["Backfacing"], fac.inputs[0])
        l.new(lp.outputs["Is Camera Ray"], fac.inputs[1])
        if _ALPHA < 0.999:
            a = n.new("ShaderNodeMath")
            a.operation = "MULTIPLY"
            a.inputs[1].default_value = _ALPHA
            l.new(fac.outputs[0], a.inputs[0])
            fac = a
        tr = n.new("ShaderNodeBsdfTransparent")
        hitam = n.new("ShaderNodeEmission")
        hitam.inputs["Color"].default_value = (0.002, 0.001, 0.001, 1.0)
        mix = n.new("ShaderNodeMixShader")
        l.new(fac.outputs[0], mix.inputs["Fac"])
        l.new(tr.outputs[0], mix.inputs[1])
        l.new(hitam.outputs[0], mix.inputs[2])
        out = n.new("ShaderNodeOutputMaterial")
        l.new(mix.outputs[0], out.inputs["Surface"])
        _MAT["garis"] = m
    return _MAT["garis"]


def mat_bloom(warna, kuat):
    """Halo aditif di sekitar sumber cahaya (bloom tanpa compositor)."""
    m, n, l = _bersihkan_nodes("bloom")
    lw = n.new("ShaderNodeLayerWeight")
    lw.inputs["Blend"].default_value = 0.5
    inv = n.new("ShaderNodeMath")
    inv.operation = "SUBTRACT"
    inv.inputs[0].default_value = 1.0
    l.new(lw.outputs["Facing"], inv.inputs[1])
    pw = n.new("ShaderNodeMath")
    pw.operation = "POWER"
    pw.inputs[1].default_value = 2.5
    l.new(inv.outputs[0], pw.inputs[0])
    st = n.new("ShaderNodeMath")
    st.operation = "MULTIPLY"
    st.inputs[1].default_value = kuat * _ALPHA
    l.new(pw.outputs[0], st.inputs[0])
    e = n.new("ShaderNodeEmission")
    e.inputs["Color"].default_value = (*warna, 1.0)
    l.new(st.outputs[0], e.inputs["Strength"])
    tr = n.new("ShaderNodeBsdfTransparent")
    add = n.new("ShaderNodeAddShader")
    l.new(tr.outputs[0], add.inputs[0])
    l.new(e.outputs[0], add.inputs[1])
    out = n.new("ShaderNodeOutputMaterial")
    l.new(add.outputs[0], out.inputs["Surface"])
    return m


# ---------------------------------------------------------------------------
# GEOMETRI
# ---------------------------------------------------------------------------
def empty(nama, induk=None, lokasi=(0, 0, 0)):
    o = bpy.data.objects.new(P + nama, None)
    o.empty_display_size = 0.05
    bpy.context.scene.collection.objects.link(o)
    o.parent = induk
    o.location = lokasi
    return o


def objek(nama, geo, bahan, induk, lokasi=(0, 0, 0), garis=0.0055, halus=True):
    verts, faces = geo
    me = bpy.data.meshes.new(P + nama)
    me.from_pydata([tuple(v) for v in verts], [], faces)
    bm = bmesh.new()
    bm.from_mesh(me)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(me)
    bm.free()
    me.polygons.foreach_set("use_smooth", [halus] * len(me.polygons))
    me.materials.append(bahan)
    me.update()
    o = bpy.data.objects.new(P + nama, me)
    bpy.context.scene.collection.objects.link(o)
    o.parent = induk
    o.location = lokasi
    o["garis"] = garis
    return o


def beri_garis(o):
    """Objek cangkang terpisah (mesh sama, jadi shape key ikut)."""
    tebal = o.get("garis", 0.0)
    if tebal <= 0:
        return None
    g = bpy.data.objects.new(o.name + "_garis", o.data)
    bpy.context.scene.collection.objects.link(g)
    g.parent = o
    d = g.modifiers.new("garis", "DISPLACE")
    d.direction = "NORMAL"
    d.mid_level = 0.0
    d.strength = tebal
    g.material_slots[0].link = "OBJECT"
    g.material_slots[0].material = mat_garis()
    for a in ("visible_shadow", "visible_diffuse", "visible_glossy",
              "visible_transmission", "visible_volume_scatter"):
        setattr(g, a, False)
    return g


def gabung(*geos):
    v, f = [], []
    for gv, gf in geos:
        n = len(v)
        v.extend(gv)
        f.extend([tuple(i + n for i in face) for face in gf])
    return v, f


def elipsoid(rx, ry, rz, pusat=(0, 0, 0), seg=24, ring=14, rot=None):
    c = Vector(pusat)
    rot = rot or Matrix.Identity(3)
    v = [c + rot @ Vector((0, 0, rz))]
    for i in range(1, ring):
        t = math.pi * i / ring
        for j in range(seg):
            p = 2 * math.pi * j / seg
            v.append(c + rot @ Vector((rx * math.sin(t) * math.cos(p),
                                       ry * math.sin(t) * math.sin(p), rz * math.cos(t))))
    v.append(c + rot @ Vector((0, 0, -rz)))
    f = [(0, 1 + j, 1 + (j + 1) % seg) for j in range(seg)]
    for i in range(ring - 2):
        a, b = 1 + i * seg, 1 + (i + 1) * seg
        f += [(a + j, b + j, b + (j + 1) % seg, a + (j + 1) % seg) for j in range(seg)]
    a, last = 1 + (ring - 2) * seg, len(v) - 1
    f += [(a + j, last, a + (j + 1) % seg) for j in range(seg)]
    return v, f


def tabung(titik, radius, seg=12, tutup=4):
    """Kapsul mengikuti polyline, ujung bulat."""
    pts = [Vector(p) for p in titik]
    rad = [radius] * len(pts) if isinstance(radius, (int, float)) else list(radius)
    tang = []
    for i in range(len(pts)):
        t = pts[min(i + 1, len(pts) - 1)] - pts[max(i - 1, 0)]
        tang.append(t.normalized())
    ref = Vector((1, 0, 0)) if abs(tang[0].x) < 0.9 else Vector((0, 1, 0))
    nrm = (ref - tang[0] * ref.dot(tang[0])).normalized()
    bingkai = []
    for i, t in enumerate(tang):
        if i:
            nrm = (tang[i - 1].rotation_difference(t) @ nrm).normalized()
        bingkai.append((nrm, t.cross(nrm).normalized()))
    cincin = []   # (pusat, radius, a, b)
    for k in range(tutup - 1, 0, -1):
        s = math.pi / 2 * k / tutup
        cincin.append((pts[0] - tang[0] * rad[0] * math.sin(s), rad[0] * math.cos(s), *bingkai[0]))
    cincin += [(pts[i], rad[i], *bingkai[i]) for i in range(len(pts))]
    for k in range(1, tutup):
        s = math.pi / 2 * k / tutup
        cincin.append((pts[-1] + tang[-1] * rad[-1] * math.sin(s), rad[-1] * math.cos(s), *bingkai[-1]))
    v = [pts[0] - tang[0] * rad[0]]
    for c, r, a, b in cincin:
        v += [c + (a * math.cos(2 * math.pi * j / seg) + b * math.sin(2 * math.pi * j / seg)) * r
              for j in range(seg)]
    v.append(pts[-1] + tang[-1] * rad[-1])
    f = [(0, 1 + (j + 1) % seg, 1 + j) for j in range(seg)]
    for i in range(len(cincin) - 1):
        a, b = 1 + i * seg, 1 + (i + 1) * seg
        f += [(a + j, a + (j + 1) % seg, b + (j + 1) % seg, b + j) for j in range(seg)]
    a, last = 1 + (len(cincin) - 1) * seg, len(v) - 1
    f += [(a + j, a + (j + 1) % seg, last) for j in range(seg)]
    return v, f


def bubut(profil, seg=32, sy=1.0):
    """Benda putar sumbu Z dari daftar (radius, z); ujung tertutup."""
    v, f = [], []
    for r, z in profil:
        v += [Vector((r * math.cos(2 * math.pi * j / seg), r * sy * math.sin(2 * math.pi * j / seg), z))
              for j in range(seg)]
    for i in range(len(profil) - 1):
        a, b = i * seg, (i + 1) * seg
        f += [(a + j, a + (j + 1) % seg, b + (j + 1) % seg, b + j) for j in range(seg)]
    f.append(tuple(range(seg - 1, -1, -1)))
    f.append(tuple(range((len(profil) - 1) * seg, len(profil) * seg)))
    return v, f


def arah(yaw, pitch):
    y, p = math.radians(yaw), math.radians(pitch)
    return Vector((math.sin(y) * math.cos(p), -math.cos(y) * math.cos(p), math.sin(p)))


def di_kepala(yaw, pitch, angkat=0.0):
    """Titik di permukaan kepala (relatif pusat kepala) dan basis (X kanan, Y ke dalam, Z atas)."""
    d = arah(yaw, pitch)
    titik = Vector((d.x * R_KEPALA, d.y * R_KEPALA * SKALA_Y, d.z * R_KEPALA))
    n = Vector((d.x, d.y / SKALA_Y, d.z)).normalized()
    yb = -n
    xb = yb.cross(Vector((0, 0, 1))).normalized()
    zb = xb.cross(yb).normalized()
    return titik + n * angkat, Matrix((xb, yb, zb)).transposed()


# ---------------------------------------------------------------------------
# KEPALA DENGAN MULUT BERLUBANG (tanpa gigi)
# ---------------------------------------------------------------------------
def _bingkai_mulut():
    s = arah(0, CIRI["mulut_pitch"])
    u = Vector((1, 0, 0))
    w = s.cross(u).normalized()
    if w.z < 0:
        w.negate()
    return s, u, w


def geo_kepala(ax, az, seg=64, ring=30, dalam=6):
    """ax/az = setengah bukaan mulut (radian). Topologi tetap -> aman untuk shape key."""
    s, u, w = _bingkai_mulut()

    def titik(t, phi, r):
        d = s * math.cos(t) + (u * math.cos(phi) + w * math.sin(phi)) * math.sin(t)
        return Vector((d.x * r, d.y * r * SKALA_Y, d.z * r))

    tepi = [1.0 / math.hypot(math.cos(2 * math.pi * j / seg) / ax,
                             math.sin(2 * math.pi * j / seg) / az) for j in range(seg)]
    cincin = []
    for k in range(dalam, 0, -1):               # rongga: dari dasar ke bibir
        q = k / dalam
        cincin.append([titik(tepi[j] * (1.0 - 0.45 * q), 2 * math.pi * j / seg,
                             R_KEPALA * (1.0 - 0.30 * q)) for j in range(seg)])
    for i in range(ring):                       # permukaan luar
        q = (i / ring) ** 1.5
        cincin.append([titik(tepi[j] + (math.pi - tepi[j]) * q, 2 * math.pi * j / seg, R_KEPALA)
                       for j in range(seg)])
    v = [p for c in cincin for p in c]
    f = []
    for i in range(len(cincin) - 1):
        a, b = i * seg, (i + 1) * seg
        f += [(a + j, a + (j + 1) % seg, b + (j + 1) % seg, b + j) for j in range(seg)]
    dasar = len(v)
    v.append(titik(0.0, 0.0, R_KEPALA * 0.68))
    f += [(dasar, (j + 1) % seg, j) for j in range(seg)]
    ujung = len(v)
    v.append(titik(math.pi, 0.0, R_KEPALA))
    a = (len(cincin) - 1) * seg
    f += [(a + j, a + (j + 1) % seg, ujung) for j in range(seg)]
    return v, f


def geo_bibir(ax, az, seg=48, tebal=0.0065, seg_t=8):
    s, u, w = _bingkai_mulut()
    v, f = [], []
    pts = []
    for j in range(seg):
        phi = 2 * math.pi * j / seg
        t = 1.0 / math.hypot(math.cos(phi) / ax, math.sin(phi) / az) + 0.008
        d = s * math.cos(t) + (u * math.cos(phi) + w * math.sin(phi)) * math.sin(t)
        pts.append(Vector((d.x * R_KEPALA, d.y * R_KEPALA * SKALA_Y, d.z * R_KEPALA)))
    for j in range(seg):
        tg = (pts[(j + 1) % seg] - pts[j - 1]).normalized()
        n = pts[j].normalized()
        b = tg.cross(n).normalized()
        n = b.cross(tg).normalized()
        v += [pts[j] + (n * math.cos(2 * math.pi * k / seg_t) + b * math.sin(2 * math.pi * k / seg_t)) * tebal
              for k in range(seg_t)]
    for j in range(seg):
        a, c = j * seg_t, ((j + 1) % seg) * seg_t
        f += [(a + k, c + k, c + (k + 1) % seg_t, a + (k + 1) % seg_t) for k in range(seg_t)]
    return v, f


def shape_keys(o, pembuat, bentuk):
    o.shape_key_add(name="Basis", from_mix=False)
    for nama, (ax, az) in bentuk.items():
        kb = o.shape_key_add(name=nama, from_mix=False)
        for i, co in enumerate(pembuat(ax, az)[0]):
            kb.data[i].co = co


def bangun_kepala(kepala, R):
    """kepala = empty di leher; isi diletakkan relatif pusat kepala."""
    pk = empty("pusat_kepala", kepala, PUSAT_KEPALA - LEHER)
    lebar = CIRI["mulut_lebar"]
    tertutup = (lebar, 0.014)
    bentuk = {"buka": (lebar * 0.92, 0.155), "o": (lebar * 0.55, 0.125)}
    kpl = objek("kepala", geo_kepala(*tertutup), mat("kulit", bump=0.06, skala=40), pk, garis=0.007)
    kpl.data.materials.append(mat("rongga", bump=0.0, isi=0.25))
    seg, dalam = 64, 6
    for i, poli in enumerate(kpl.data.polygons):
        if i < seg * dalam or (seg * (dalam + 29) <= i < seg * (dalam + 29) + seg):
            poli.material_index = 1
    shape_keys(kpl, geo_kepala, bentuk)
    bibir = objek("bibir", geo_bibir(*tertutup), mat("bibir"), pk, garis=0.0028)
    shape_keys(bibir, geo_bibir, bentuk)
    R["mulut"] = [kpl.data.shape_keys, bibir.data.shape_keys]

    R["mata"], R["alis"], R["kelopak"] = [], [], []
    for s, nm in ((-1, "kanan"), (1, "kiri")):
        yaw = s * CIRI["mata_yaw"]
        pos, B = di_kepala(yaw, CIRI["mata_pitch"], 0.0)
        e = empty("mata_" + nm, pk, pos)
        e.rotation_euler = B.to_euler()
        mw, mh = CIRI["mata_lebar"], CIRI["mata_tinggi"]
        R["mata"] += [
            objek("sklera_" + nm, elipsoid(mw, 0.016, mh), mat("putih", bump=0.0, isi=0.55), e, garis=0.0045),
            objek("pupil_" + nm, elipsoid(mw * 0.55, 0.010, mh * 0.58, (-s * 0.004, -0.013, -0.004)),
                  mat("hitam", bump=0.0), e, garis=0),
            objek("kilau_" + nm, elipsoid(0.009, 0.005, 0.010, (-0.010, -0.0225, 0.012)),
                  mat_emisi("kilau", (1, 1, 1), 1.0), e, garis=0),
        ]
        # mata terpejam (dipakai saat menangis)
        busur = [(mw * t, -0.012, -0.010 + 0.022 * (1 - t * t)) for t in (-1, -0.6, -0.2, 0.2, 0.6, 1)]
        R["kelopak"].append(objek("pejam_" + nm, tabung(busur, 0.0085), mat("hitam", bump=0.0), e, garis=0))

        titik = []
        for k in range(6):
            t = k / 5.0
            yw = s * (CIRI["mata_yaw"] - 9 + 18 * t)
            pt = CIRI["alis_pitch"] + 2.2 * math.sin(math.pi * t)
            titik.append(di_kepala(yw, pt, 0.006)[0])
        tengah = (titik[2] + titik[3]) / 2
        al = objek("alis_" + nm, tabung([p - tengah for p in titik],
                                        [CIRI["alis_tebal"] * r for r in (0.8, 1, 1, 0.95, 0.85, 0.6)]),
                   mat("rambut", skala=180), pk, tengah, garis=0)
        R["alis"].append((al, s))

        # telinga
        tp, _ = di_kepala(s * 93, -6, 0.004)
        tb = CIRI["telinga_besar"]
        objek("telinga_" + nm, elipsoid(0.032, tb * 0.62, tb, tp), mat("kulit"), pk)

    hp, _ = di_kepala(0, CIRI["hidung_pitch"], 0.006)
    hb = CIRI["hidung_besar"]
    objek("hidung", elipsoid(hb, hb * 0.85, hb * 0.80, hp), mat("kulit", isi=0.34), pk, garis=0.0045)
    if CIRI["kumis"]:
        geos = []
        for s in (-1, 1):
            geos.append(tabung([di_kepala(s * y, p, 0.006)[0] for y, p in
                                ((1.0, -20.5), (5.5, -20.8), (10.5, -22.5), (14.0, -24.5))],
                               (0.012, 0.014, 0.010, 0.004), seg=10))
        objek("kumis", gabung(*geos), mat("rambut", skala=200), pk, garis=0)
    if CIRI["tahi_lalat"]:
        tl, _ = di_kepala(*CIRI["tahi_lalat"], 0.002)
        objek("tahi_lalat", elipsoid(0.008, 0.008, 0.008, tl, 10, 8), mat("rambut"), pk, garis=0)

    # air mata (dua tetes per sisi)
    R["airmata"] = []
    for s in (-1, 1):
        jalur = [di_kepala(s * (CIRI["mata_yaw"] + 1 + 0.35 * k), -9 - 4.2 * k, 0.012)[0] for k in range(6)]
        alir = objek("alir_%d" % s, tabung(jalur, (0.004, 0.006, 0.007, 0.008, 0.009, 0.011)),
                     mat("airmata", bump=0.0, isi=0.9), pk, garis=0.002)
        tetes = objek("tetes_%d" % s, elipsoid(0.014, 0.012, 0.019), mat("airmata", bump=0.0, isi=0.9),
                      pk, jalur[-1], garis=0.003)
        R["airmata"].append((alir, tetes, jalur))

    # rambut: cangkang kepala bagian samping-belakang
    v, f = elipsoid(R_KEPALA * 1.035, R_KEPALA * SKALA_Y * 1.035, R_KEPALA * 1.035, seg=64, ring=40)

    def pakai(face):
        c = sum((v[i] for i in face), Vector()) / len(face)
        samping = c.y > 0.035 or (c.z > 0.17 and c.y > -0.20) or (abs(c.x) > 0.27 and c.y > -0.08 and c.z > -0.03)
        atas_telinga = not (abs(c.x) > 0.26 and -0.10 < c.z < 0.045 and -0.08 < c.y < 0.09)
        return samping and c.z > -0.19 and atas_telinga

    faces = [fc for fc in f if pakai(fc)]
    idx = {}
    for fc in faces:
        for i in fc:
            idx.setdefault(i, len(idx))
    vv = [v[i] for i in idx]
    ff = [tuple(idx[i] for i in fc) for fc in faces]
    objek("rambut", (vv, ff), mat("rambut", bump=0.5, skala=130, isi=0.5), pk, garis=0.005)

    # topi kondektur
    topi = empty("topi", pk, (0, 0.005, 0))
    objek("topi_band", bubut([(0.272, 0.195), (0.278, 0.200), (0.284, 0.275)], 48, 0.96),
          mat("merah"), topi, garis=0.005)
    objek("topi_mahkota", bubut([(0.284, 0.276), (0.320, 0.345), (0.332, 0.378), (0.300, 0.398),
                                 (0.150, 0.410)], 48, 0.96), mat("seragam", skala=90), topi, garis=0.006)
    # lidah topi
    n = 24
    vv, ff = [], []
    for z_off in (0.0, -0.014):
        for k in range(n + 1):
            a = math.radians(-58 + 116 * k / n)
            for rr, z in ((0.262, 0.212), (0.262 + 0.100 * math.cos(a * 1.35), 0.178)):
                vv.append(Vector((rr * math.sin(a), -rr * math.cos(a) * 0.98, z + z_off)))
    m = 2 * (n + 1)
    for k in range(n):
        a, b = 2 * k, 2 * k + 2
        ff += [(a, b, b + 1, a + 1), (m + a, m + a + 1, m + b + 1, m + b),
               (a + 1, b + 1, m + b + 1, m + a + 1), (a, m + a, m + b, b)]
    ff += [(0, 1, m + 1, m), (2 * n, m + 2 * n, m + 2 * n + 1, 2 * n + 1)]
    objek("topi_lidah", (vv, ff), mat("hitam", isi=0.8), topi, garis=0.005, halus=False)
    objek("topi_lencana", elipsoid(0.038, 0.012, 0.038, (0, -0.283, 0.262)), mat("kuningan"), topi, garis=0.004)
    sayap = gabung(*[tabung([(s * 0.035, -0.280, 0.262), (s * 0.075, -0.274, 0.270),
                             (s * 0.105, -0.262, 0.282)], (0.011, 0.008, 0.004)) for s in (-1, 1)])
    objek("topi_sayap", sayap, mat("kuningan"), topi, garis=0.003)
    R["kepala"] = kepala


# ---------------------------------------------------------------------------
# BADAN
# ---------------------------------------------------------------------------
def bangun_badan(root):
    badan = empty("badan", root)
    objek("jas", bubut([(0.150, 0.455), (0.182, 0.475), (0.170, 0.590), (0.180, 0.720),
                        (0.192, 0.800), (0.160, 0.860), (0.080, 0.895)], 40, 0.78),
          mat("seragam", skala=90), badan, garis=0.007)
    objek("leher", tabung([(0, 0, 0.86), (0, 0, 0.97)], 0.070), mat("kulit"), badan)

    def depan(z, angkat=0.006):
        prof = [(0.475, 0.182), (0.590, 0.170), (0.720, 0.180), (0.800, 0.192), (0.860, 0.160), (0.895, 0.080)]
        for (z0, r0), (z1, r1) in zip(prof, prof[1:]):
            if z0 <= z <= z1:
                return -(r0 + (r1 - r0) * (z - z0) / (z1 - z0)) * 0.78 - angkat
        return -0.14

    # kemeja putih, kerah, dasi
    baju = [Vector((-0.055, depan(0.872), 0.872)), Vector((0.055, depan(0.872), 0.872)),
            Vector((0, depan(0.730), 0.730))]
    vb = baju + [p + Vector((0, 0.012, 0)) for p in baju]
    objek("kemeja", (vb, [(0, 1, 2), (3, 5, 4), (0, 3, 4, 1), (1, 4, 5, 2), (2, 5, 3, 0)]),
          mat("putih"), badan, garis=0.003, halus=False)
    objek("dasi", tabung([(0, depan(0.855, 0.016), 0.855), (0, depan(0.800, 0.016), 0.800),
                          (0, depan(0.745, 0.016), 0.745)], (0.012, 0.019, 0.008)),
          mat("merah"), badan, garis=0.003)
    for s in (-1, 1):
        objek("kerah_%d" % s, tabung([(s * 0.040, depan(0.885, 0.010), 0.885),
                                      (s * 0.085, depan(0.840, 0.012), 0.840),
                                      (s * 0.010, depan(0.722, 0.014), 0.722)], (0.016, 0.022, 0.008)),
              mat("seragam_tua"), badan, garis=0.004)
        # saku + tanda pangkat
        objek("saku_%d" % s, tabung([(s * 0.060, depan(0.665), 0.665), (s * 0.125, depan(0.665) + 0.018, 0.665)],
                                    0.008), mat("seragam_tua"), badan, garis=0.003)
        objek("pangkat_%d" % s, tabung([(s * 0.095, -0.020, 0.872), (s * 0.165, -0.020, 0.840)], 0.018),
              mat("merah"), badan, garis=0.004)
    for i, z in enumerate((0.690, 0.625, 0.560)):
        objek("kancing_%d" % i, elipsoid(0.017, 0.010, 0.017, (0, depan(z, 0.004), z), 14, 8),
              mat("kuningan"), badan, garis=0.0028)
    objek("papan_nama", tabung([(0.060, depan(0.730, 0.008), 0.732), (0.115, depan(0.730, 0.008) + 0.016, 0.732)],
                               0.011), mat("kuningan"), badan, garis=0.003)
    objek("sabuk", bubut([(0.178, 0.492), (0.190, 0.500), (0.188, 0.530), (0.174, 0.538)], 40, 0.79),
          mat("sepatu"), badan, garis=0.004)
    objek("gesper", elipsoid(0.028, 0.012, 0.022, (0, -0.154, 0.515)), mat("kuningan"), badan, garis=0.003)

    # kaki, celana, sepatu (alas tepat di z = 0)
    objek("pinggul", elipsoid(0.150, 0.112, 0.075, (0, 0, 0.475)), mat("seragam_tua"), badan)
    for s in (-1, 1):
        objek("celana_%d" % s, tabung([(s * 0.078, 0, 0.455), (s * 0.090, 0, 0.270), (s * 0.095, 0, 0.095)],
                                      (0.078, 0.066, 0.058)), mat("seragam_tua", skala=90), badan)
        v, f = elipsoid(0.076, 0.125, 0.058, (s * 0.097, -0.040, 0.050), 28, 16)
        v = [Vector((p.x, p.y, max(p.z, 0.0))) for p in v]
        objek("sepatu_%d" % s, (v, f), mat("sepatu", bump=0.05), badan, garis=0.006)
    return badan


# ---------------------------------------------------------------------------
# TANGAN, PROP
# ---------------------------------------------------------------------------
def geo_tangan(s, bentuk):
    """Lokal: pergelangan di (0,0,0), jari ke -Z, telapak ke s*X, ibu jari di -Y."""
    def V(x, y, z):
        return Vector((s * x, y, z))

    geos = [elipsoid(0.028, 0.047, 0.045, V(0, 0, -0.040), 20, 12)]
    kol = (-0.033, -0.011, 0.011, 0.033)
    for i, y in enumerate(kol):
        kepal = [V(0.000, y, -0.072), V(0.014, y, -0.098), V(0.043, y, -0.093), V(0.050, y, -0.062)]
        if bentuk == "tunjuk" and i == 0:
            jalur = [V(0, y, -0.070), V(0.000, y, -0.115), V(0.000, y, -0.165)]
        elif bentuk == "usap":
            tekuk = (0.0, 0.25, 0.6, 0.9)[i]
            jalur = [V(0, y, -0.072), V(0.004 + 0.012 * tekuk, y, -0.110),
                     V(0.012 + 0.035 * tekuk, y, -0.140 + 0.040 * tekuk)]
        else:
            jalur = kepal
        rad = [0.0128] * (len(jalur) - 1) + [0.0112]
        geos.append(tabung(jalur, rad, seg=10))
    if bentuk in ("pelubang", "lentera", "anak"):
        jempol = [V(0.006, -0.038, -0.028), V(0.040, -0.054, -0.052), V(0.050, -0.040, -0.070)]
    elif bentuk in ("kepal", "tunjuk"):
        jempol = [V(0.006, -0.038, -0.028), V(0.040, -0.046, -0.060), V(0.060, -0.022, -0.072)]
    else:
        jempol = [V(0.006, -0.038, -0.028), V(0.022, -0.068, -0.055), V(0.028, -0.072, -0.085)]
    geos.append(tabung(jempol, (0.018, 0.015, 0.012), seg=10))
    return gabung(*geos)


def titik_genggam(s):
    return Vector((s * 0.027, 0.0, -0.071))


def geo_pelubang(g):
    """Dua gagang menembus kepalan (sumbu Y), rahang di depan."""
    k = 1.25   # sedikit dibesarkan supaya terbaca
    geos_b, geos_k = [], []
    for dz in (0.010, -0.010):
        geos_b.append(tabung([g + k * Vector((0, 0.050, dz * 1.3)), g + k * Vector((0, -0.060, dz * 0.7)),
                              g + k * Vector((0, -0.095, -dz * 0.6)), g + k * Vector((0, -0.140, -dz * 1.8))],
                             (0.0085, 0.0085, 0.010, 0.011), seg=10))
    geos_b.append(elipsoid(0.014, 0.014, 0.014, g + k * Vector((0, -0.082, 0)), 12, 8))
    geos_k.append(elipsoid(0.017, 0.017, 0.010, g + k * Vector((0, -0.140, 0.020)), 14, 8))
    geos_k.append(elipsoid(0.017, 0.017, 0.010, g + k * Vector((0, -0.140, -0.020)), 14, 8))
    return gabung(*geos_b), gabung(*geos_k)


def bangun_lentera(induk):
    """Origin = titik genggam (pegangan sepanjang Y); badan lentera menggantung."""
    e = empty("lentera", induk)
    pegang = tabung([(0, -0.066, 0), (0, 0.066, 0)], 0.0095)
    kawat = [tabung([(0, y, 0), (0, y * 1.15, -0.040), (0, y * 0.75, -0.082)], 0.0055, seg=8)
             for y in (-0.064, 0.064)]
    bagian = [objek("lentera_pegangan", gabung(pegang, *kawat), mat("baja"), e, garis=0.0035)]
    bagian.append(objek("lentera_atap", bubut([(0.066, -0.108), (0.052, -0.092), (0.030, -0.078),
                                               (0.014, -0.066)], 24), mat("lentera"), e, garis=0.004))
    bagian.append(objek("lentera_kaca", bubut([(0.038, -0.196), (0.050, -0.170), (0.048, -0.135),
                                               (0.036, -0.110)], 24),
                        mat_emisi("api", (1.0, 0.48, 0.07), 1.6), e, garis=0.0035))
    tiang = gabung(*[tabung([(0.054 * math.cos(a), 0.054 * math.sin(a), -0.200),
                             (0.054 * math.cos(a), 0.054 * math.sin(a), -0.106)], 0.0048, seg=8)
                     for a in (math.radians(d) for d in (45, 135, 225, 315))])
    bagian.append(objek("lentera_tiang", tiang, mat("lentera"), e, garis=0.0025))
    bagian.append(objek("lentera_dasar", bubut([(0.050, -0.232), (0.064, -0.222), (0.060, -0.196),
                                                (0.040, -0.190)], 24), mat("lentera"), e, garis=0.004))
    halo = objek("lentera_bloom", elipsoid(0.140, 0.140, 0.140, (0, 0, -0.152), 32, 20),
                 mat_bloom((1.0, 0.45, 0.08), 0.55), e, garis=0)
    for a in ("visible_shadow", "visible_diffuse", "visible_glossy", "visible_transmission"):
        setattr(halo, a, False)
    lampu = bpy.data.lights.new(P + "cahaya_lentera", "POINT")
    lampu.energy = 2.5 * _ALPHA
    lampu.color = (1.0, 0.55, 0.15)
    lampu.shadow_soft_size = 0.03
    lo = bpy.data.objects.new(P + "cahaya_lentera", lampu)
    bpy.context.scene.collection.objects.link(lo)
    lo.parent = e
    lo.location = (0, 0, -0.152)
    for o in bagian:
        if o.name.startswith(P + "lentera_kaca"):
            o.visible_shadow = False   # cahaya titik tembus kaca
    return e


def bangun_lengan(badan, s_sisi, R):
    """s_sisi: -1 kanan karakter, +1 kiri. Rantai: bahu -> siku (rot X saja) -> pergelangan."""
    nm = "kanan" if s_sisi < 0 else "kiri"
    bahu = empty("bahu_" + nm, badan, (s_sisi * BAHU_X, 0, BAHU_Z))
    siku = empty("siku_" + nm, bahu, (0, 0, -L_ATAS))
    perg = empty("pergelangan_" + nm, siku, (0, 0, -L_BAWAH))
    bahu.rotation_mode = perg.rotation_mode = "QUATERNION"
    kain = mat("seragam", skala=90)
    objek("lengan_atas_" + nm, tabung([(0, 0, 0), (0, 0, -L_ATAS)], (0.064, 0.050), seg=16),
          kain, bahu, garis=0.006)
    objek("lengan_bawah_" + nm, tabung([(0, 0, 0), (0, 0, -L_BAWAH + 0.02)], (0.050, 0.040), seg=16),
          kain, siku, garis=0.006)
    objek("manset_" + nm, tabung([(0, 0, -L_BAWAH + 0.050), (0, 0, -L_BAWAH + 0.018)], 0.043, seg=16),
          mat("seragam_tua"), siku, garis=0.0035)
    s_telapak = -s_sisi
    tangan = {}
    daftar = ("pelubang", "kepal", "tunjuk", "usap", "anak", "santai") if s_sisi < 0 else ("lentera",)
    for b in daftar:
        tangan[b] = [objek("tangan_%s_%s" % (nm, b), geo_tangan(s_telapak, b), mat("kulit"), perg, garis=0.0042)]
    R[nm] = {"bahu": bahu, "siku": siku, "perg": perg, "tangan": tangan, "s": s_telapak, "sisi": s_sisi}


def bangun_prop(R, badan):
    ka, ki = R["kanan"], R["kiri"]
    gb, gk = geo_pelubang(titik_genggam(ka["s"]))
    ka["tangan"]["pelubang"] += [
        objek("pelubang_gagang", gb, mat("baja", bump=0.05), ka["perg"], garis=0.0035),
        objek("pelubang_rahang", gk, mat("kuningan"), ka["perg"], garis=0.0035)]
    # pelubang cadangan terjepit di sabuk (dipakai saat tangan kanan sibuk)
    e = empty("pelubang_sabuk", badan, (-0.100, -0.160, 0.500))
    e.rotation_euler = (math.radians(90), 0, 0)   # rahang menghadap bawah
    gb, gk = geo_pelubang(Vector((0, 0, 0)))
    R["pelubang_sabuk"] = [objek("sabuk_gagang", gb, mat("baja"), e, garis=0.0035),
                           objek("sabuk_rahang", gk, mat("kuningan"), e, garis=0.0035)]
    lt = bangun_lentera(ki["perg"])
    lt.location = titik_genggam(ki["s"])
    R["lentera"] = lt


# ---------------------------------------------------------------------------
# PROKSI (hanya untuk pratinjau, bukan bagian karakter)
# ---------------------------------------------------------------------------
def bangun_proksi(root, R):
    pintu = empty("proksi_pintu", root)
    d = []
    y = -0.545
    d.append(objek("pintu", tabung([(-0.33, y, 0.10), (-0.33, y, 1.55)], 0.030), mat("pintu"), pintu))
    panel_v = [Vector((x, yy, z)) for yy in (y - 0.02, y + 0.02) for x, z in
               ((-0.34, 0.0), (0.02, 0.0), (0.02, 1.58), (-0.34, 1.58))]
    panel_f = [(0, 1, 2, 3), (7, 6, 5, 4), (0, 4, 5, 1), (1, 5, 6, 2), (2, 6, 7, 3), (3, 7, 4, 0)]
    d.append(objek("pintu_panel", (panel_v, panel_f), mat("pintu"), pintu, halus=False))
    R["proksi_pintu"] = d
    for o in d:
        beri_garis(o)

    a = []
    s = R["kanan"]["s"]
    g = titik_genggam(s)
    perg = R["kanan"]["perg"]
    a.append(objek("anak_tangan", tabung([g + Vector((0, -0.045, 0)), g + Vector((0, 0.035, 0))], 0.022),
                   mat("kulit_anak"), perg, garis=0.004))
    a.append(objek("anak_lengan", tabung([g + Vector((0, 0.035, 0)), g + Vector((s * 0.02, 0.105, -0.045)),
                                          g + Vector((s * 0.03, 0.150, -0.130))], (0.022, 0.024, 0.030)),
                   mat("kulit_anak"), perg, garis=0.004))
    R["proksi_anak"] = a
    for o in a:
        beri_garis(o)


# ---------------------------------------------------------------------------
# POSE
# ---------------------------------------------------------------------------
def basis_tangan(jari, telapak, s):
    z = -Vector(jari).normalized()
    x = Vector(telapak) * s
    x = (x - z * x.dot(z)).normalized()
    y = z.cross(x).normalized()
    return Matrix((x, y, z)).transposed()


def ik_lengan(S, W, kutub):
    """Kembalikan (rotasi_bahu 3x3, sudut_siku_derajat). Siku selalu 0..-SIKU_MAKS."""
    a, b = L_ATAS, L_BAWAH
    ke = W - S
    dmin = math.sqrt(a * a + b * b + 2 * a * b * math.cos(math.radians(SIKU_MAKS)))
    d = min(max(ke.length, dmin), a + b - 1e-4)
    u = ke.normalized()
    cos_a = (a * a + d * d - b * b) / (2 * a * d)
    sin_a = math.sqrt(max(0.0, 1 - cos_a * cos_a))
    k = Vector(kutub)
    k = (k - u * k.dot(u)).normalized()
    siku = S + u * (a * cos_a) + k * (a * sin_a)
    atas = (siku - S).normalized()
    bawah = (S + u * d - siku).normalized()
    tekuk = atas.angle(bawah)
    tegak = bawah - atas * bawah.dot(atas)
    if tegak.length < 1e-5:
        tegak = -k
    z = -atas
    y = -tegak.normalized()
    x = y.cross(z).normalized()
    return Matrix((x, y, z)).transposed(), -math.degrees(tekuk)


def _v(*a):
    return Vector(a)


# wrist = target pergelangan (ruang root), kutub = arah siku, jari/telapak = orientasi tangan
_LENTERA = dict(wrist=_v(0.325, -0.050, 0.405), kutub=(0.6, 0.8, 0.0), bahu=_v(0, 0, 0))

POSE = {
    "berdiri": dict(
        kanan=dict(wrist=_v(-0.315, -0.080, 0.415), kutub=(-0.6, 0.8, 0), jari=(-0.05, -0.15, -1),
                   telapak=(0.70, -0.70, 0), bentuk="pelubang")),
    "genggam_anak": dict(
        kanan=dict(wrist=_v(-0.385, -0.040, 0.440), kutub=(-0.4, 0.9, 0), jari=(-0.12, 0, -1),
                   telapak=(0, -1, 0), bentuk="anak"),
        kepala=(8, 0, -16)),
    "hantam_siap": dict(
        kanan=dict(wrist=_v(-0.270, -0.270, 0.930), kutub=(-1, 0.1, -0.5), jari=(0, -0.55, 0.85),
                   telapak=(1, 0, 0), bentuk="kepal", bahu=_v(0, -0.01, 0.02)),
        kepala=(3, 0, 0), alis=-14, mulut=("o", 0.6), pintu=True),
    "hantam_kena": dict(
        kanan=dict(wrist=_v(-0.205, -0.415, 0.850), kutub=(-1, 0.2, -0.5), jari=(0, -1, 0.15),
                   telapak=(1, 0, 0), bentuk="kepal", bahu=_v(0, -0.035, 0.01)),
        kepala=(6, 0, 0), alis=-20, mulut=("buka", 1.0), pintu=True),
    "menangis": dict(
        kanan=dict(mata=True, kutub=(-0.75, -0.35, -0.6), jari=(0.10, 0.45, 0.90),
                   telapak=(0.3, 0.9, -0.4), bentuk="usap", bahu=_v(0.01, -0.035, 0.050)),
        kepala=(13, -6, 0), alis=18, mulut=("o", 0.45), tangis=True),
    "menunjuk": dict(
        kanan=dict(wrist=_v(-0.310, -0.450, 0.855), kutub=(-0.7, 0.2, -0.7), jari=(-0.20, -1, 0.05),
                   telapak=(1, 0, -0.3), bentuk="tunjuk", bahu=_v(0, -0.02, 0.01)),
        kepala=(0, 0, -12), alis=-10),
    "bicara": dict(
        kanan=dict(wrist=_v(-0.330, -0.250, 0.650), kutub=(-0.7, 0.6, -0.4), jari=(-0.2, -1, 0.1),
                   telapak=(0.3, 0, 1), bentuk="santai"),
        mulut=("buka", 0.8)),
}


def _kunci(obj, data, frame):
    if frame is not None:
        obj.keyframe_insert(data, frame=frame)


def _tampil(objs, ya, frame):
    for o in objs:
        for t in [o] + [c for c in o.children if c.name.endswith("_garis")]:
            t.hide_render = not ya
            t.hide_viewport = not ya
            _kunci(t, "hide_render", frame)
            _kunci(t, "hide_viewport", frame)


def set_mulut(root, bentuk=None, nilai=0.0, frame=None):
    for sk in _REG[root.name]["mulut"]:
        for kb in sk.key_blocks[1:]:
            kb.value = nilai if kb.name == bentuk else 0.0
            _kunci(kb, "value", frame)


def set_pose(root, nama, frame=None, proksi=False):
    """Terapkan pose. proksi=True memunculkan pintu / tangan anak contoh."""
    R = _REG[root.name]
    p = POSE[nama]
    kep = R["kepala"]
    rk = tuple(math.radians(a) for a in p.get("kepala", (0, 0, 0)))
    kep.rotation_euler = rk
    _kunci(kep, "rotation_euler", frame)
    M_kep = Matrix.Translation(LEHER) @ kep.rotation_euler.to_matrix().to_4x4()

    for nm in ("kanan", "kiri"):
        A = R[nm]
        s, sisi = A["s"], A["sisi"]
        if nm == "kiri":
            cfg = dict(_LENTERA, jari=(0, 0, -1), telapak=(-1, 0, 0), bentuk="lentera")
        else:
            cfg = p["kanan"]
        S = Vector((sisi * BAHU_X, 0, BAHU_Z)) + cfg.get("bahu", _v(0, 0, 0))
        H = basis_tangan(cfg["jari"], cfg["telapak"], s)
        if cfg.get("mata"):
            # ujung jari telunjuk menempel tepat di bawah mata kanan (mengikuti miringnya kepala)
            sasaran = M_kep @ (PUSAT_KEPALA - LEHER +
                               di_kepala(sisi * (CIRI["mata_yaw"] + 5), CIRI["mata_pitch"] - 4, 0.050)[0])
            W = sasaran - H @ Vector((s * 0.012, -0.033, -0.138))
        else:
            W = cfg["wrist"]
        Rb, siku = ik_lengan(S, W, cfg["kutub"])
        q = Rb.to_quaternion()
        q.make_compatible(A["bahu"].rotation_quaternion)
        A["bahu"].location = S
        A["bahu"].rotation_quaternion = q
        A["siku"].rotation_euler = (math.radians(siku), 0, 0)
        lokal = (Rb @ Matrix.Rotation(math.radians(siku), 3, "X")).inverted() @ H
        qt = lokal.to_quaternion()
        qt.make_compatible(A["perg"].rotation_quaternion)
        A["perg"].rotation_quaternion = qt
        for o, dp in ((A["bahu"], "location"), (A["bahu"], "rotation_quaternion"),
                      (A["siku"], "rotation_euler"), (A["perg"], "rotation_quaternion")):
            _kunci(o, dp, frame)
        for b, objs in A["tangan"].items():
            _tampil(objs, b == cfg["bentuk"], frame)

    _tampil(R["pelubang_sabuk"], p["kanan"]["bentuk"] != "pelubang", frame)

    tangis = p.get("tangis", False)
    _tampil(R["mata"], not tangis, frame)
    _tampil(R["kelopak"], tangis, frame)
    for alir, tetes, jalur in R["airmata"]:
        _tampil([alir, tetes], tangis, frame)
        tetes.location = jalur[-1]
        _kunci(tetes, "location", frame)
    for al, s in R["alis"]:
        al.rotation_euler = (0, math.radians(s * p.get("alis", 0)), 0)
        _kunci(al, "rotation_euler", frame)
    m = p.get("mulut")
    set_mulut(root, m[0] if m else None, m[1] if m else 0.0, frame)

    _tampil(R["proksi_pintu"], proksi and p.get("pintu", False), frame)
    _tampil(R["proksi_anak"], proksi and nama == "genggam_anak", frame)


def animasi_demo(root, proksi=False):
    """24 fps: tiap pose ditahan, transisi 10 frame."""
    urut = [("berdiri", 1, 20), ("genggam_anak", 31, 55), ("berdiri", 65, 70),
            ("hantam_siap", 80, 84), ("hantam_kena", 88, 90), ("hantam_siap", 95, 97),
            ("hantam_kena", 101, 104), ("berdiri", 114, 116), ("menangis", 130, 165),
            ("berdiri", 178, 182), ("menunjuk", 192, 215), ("bicara", 227, 290)]
    for nama, a, b in urut:
        set_pose(root, nama, a, proksi)
        set_pose(root, nama, b, proksi)
    # tetes air mata meluncur, lalu mulut bicara
    for alir, tetes, jalur in _REG[root.name]["airmata"]:
        for i in range(0, 36, 3):
            tetes.location = jalur[(i // 3) % len(jalur)]
            tetes.keyframe_insert("location", frame=130 + i)
    pola = [(None, 0), ("buka", 0.9), ("buka", 0.25), ("o", 0.9), (None, 0), ("buka", 0.6), ("o", 0.4)]
    for i, f in enumerate(range(227, 291, 3)):
        set_mulut(root, *pola[i % len(pola)], frame=f)
    sc = bpy.context.scene
    sc.frame_start, sc.frame_end = 1, 290
    sc.render.fps = 24


# ---------------------------------------------------------------------------
# API UTAMA
# ---------------------------------------------------------------------------
def buat_darto_muda(alpha=1.0):
    """Bangun Darto muda, kembalikan root (origin di telapak kaki)."""
    global _ALPHA
    _ALPHA = float(alpha)
    _MAT.clear()
    root = empty("darto_muda")
    R = {}
    badan = bangun_badan(root)
    kepala = empty("kepala_sendi", badan, LEHER)
    bangun_kepala(kepala, R)
    bangun_lengan(badan, -1, R)
    bangun_lengan(badan, 1, R)
    bangun_prop(R, badan)

    semua = [o for o in root.children_recursive if o.type == "MESH"]
    for o in semua:
        beri_garis(o)
    bangun_proksi(root, R)
    _REG[root.name] = R
    set_pose(root, "berdiri")
    bpy.context.view_layer.update()
    return root


# ---------------------------------------------------------------------------
# SCENE, RENDER, MAIN
# ---------------------------------------------------------------------------
def siapkan_scene():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    sc.render.engine = "CYCLES"
    sc.cycles.samples = 48
    sc.cycles.use_denoising = True
    sc.cycles.transparent_max_bounces = 64
    sc.render.resolution_x, sc.render.resolution_y = 720, 1280
    sc.view_settings.view_transform = "Standard"
    sc.view_settings.look = "None"

    w = bpy.data.worlds.new(P + "langit")
    sc.world = w
    w.use_nodes = True
    n, l = w.node_tree.nodes, w.node_tree.links
    bg = n["Background"]
    lp = n.new("ShaderNodeLightPath")
    mix = n.new("ShaderNodeMix")
    mix.data_type = "RGBA"
    mix.inputs[6].default_value = (0.10, 0.11, 0.14, 1)    # cahaya isi
    mix.inputs[7].default_value = (0.42, 0.55, 0.62, 1)    # latar di kamera
    l.new(lp.outputs["Is Camera Ray"], mix.inputs[0])
    l.new(mix.outputs[2], bg.inputs["Color"])

    sun = bpy.data.lights.new(P + "matahari", "SUN")
    sun.energy = 2.4
    sun.color = (1.0, 0.94, 0.85)
    sun.angle = math.radians(2)
    so = bpy.data.objects.new(P + "matahari", sun)
    sc.collection.objects.link(so)
    so.rotation_euler = ARAH_MATAHARI


def siapkan_studio():
    """Lantai (menerima bayangan) + kamera."""
    sc = bpy.context.scene
    m = bpy.data.materials.new(P + "lantai")
    m.use_nodes = True
    bs = m.node_tree.nodes["Principled BSDF"]
    bs.inputs["Base Color"].default_value = (0.20, 0.17, 0.14, 1)
    bs.inputs["Roughness"].default_value = 1.0
    me = bpy.data.meshes.new(P + "lantai")
    me.from_pydata([(-6, -6, -0.001), (6, -6, -0.001), (6, 6, -0.001), (-6, 6, -0.001)], [], [(0, 1, 2, 3)])
    me.materials.append(m)
    sc.collection.objects.link(bpy.data.objects.new(P + "lantai", me))
    cam = bpy.data.cameras.new(P + "kamera")
    cam.lens = 85
    co = bpy.data.objects.new(P + "kamera", cam)
    sc.collection.objects.link(co)
    sc.camera = co
    atur_kamera(-22)


def atur_kamera(yaw, jarak=4.9, tinggi=1.25, lihat=0.84):
    co = bpy.context.scene.camera
    a = math.radians(yaw)
    co.location = (jarak * math.sin(a), -jarak * math.cos(a), tinggi)
    co.rotation_euler = (Vector((0, 0, lihat)) - co.location).to_track_quat("-Z", "Y").to_euler()


def main():
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []

    def opsi(nama):
        return argv[argv.index(nama) + 1] if nama in argv and argv.index(nama) + 1 < len(argv) else None

    siapkan_scene()
    root = buat_darto_muda(alpha=1.0)
    siapkan_studio()

    folder = opsi("--render")
    if folder:
        sc = bpy.context.scene
        sc.cycles.samples = int(opsi("--samples") or 48)
        os.makedirs(folder, exist_ok=True)
        yaw = {"berdiri": -18, "genggam_anak": -12, "hantam_siap": -68, "hantam_kena": -68,
               "menangis": -20, "menunjuk": 38, "bicara": -10}
        for nama in POSE:
            set_pose(root, nama, proksi=True)
            atur_kamera(yaw[nama], jarak=6.0 if nama == "menunjuk" else 5.3)
            sc.render.filepath = os.path.abspath(os.path.join(folder, "darto_%s.png" % nama))
            bpy.ops.render.render(write_still=True)

    animasi_demo(root)
    bpy.context.scene.frame_set(1)
    atur_kamera(-22)
    blend = opsi("--blend")
    if blend:
        bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath(blend))
    print("DARTO_MUDA_SELESAI")


if __name__ == "__main__":
    main()
