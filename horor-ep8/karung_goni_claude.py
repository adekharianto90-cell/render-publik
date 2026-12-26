# karung_goni.py : karung goni lomba lompat karung (Blender 4.5, bpy)
# Satu objek per panggilan. Sumbu: Z atas, anak menghadap -Y, lantai z = 0.
import math
import bpy

try:
    G                      # helper proyek, bila sudah ada di namespace
except NameError:
    G = None

# ---------------- UKURAN (meter), sesuaikan dengan rig ----------------
PINGGANG_Z = 0.42          # tinggi mulut karung saat anak berdiri
BADAN_RX, BADAN_RY = 0.14, 0.11   # setengah lebar / tebal pinggang
KAKI_X, KAKI_R = 0.075, 0.045     # posisi X tiap kaki dan jari-jarinya
KAKI_DEPAN = 0.09          # jangkauan sepatu ke depan/belakang
CELAH = 0.012              # jarak aman kaki ke kain
TEBAL_OUTLINE = 0.004
LANTAI = TEBAL_OUTLINE + 0.001    # outline tidak tembus tanah
TELAPAK_Z = LANTAI + 0.004        # taruh telapak kaki di ketinggian ini
USE_G_OUTLINE = False      # True: pakai G.outline_of (cek ia ikut shape key)

N = 72                     # segmen keliling
NT = 34                    # ring tinggi
KELILING = 1.05            # untuk skala UV anyaman
TAU = 2 * math.pi


# ---------------- GEOMETRI ----------------
def interp(t, xs, ys):
    if t <= xs[0]:
        return ys[0]
    for i in range(1, len(xs)):
        if t <= xs[i]:
            k = (t - xs[i-1]) / (xs[i] - xs[i-1])
            k = k * k * (3 - 2 * k)
            return ys[i-1] + (ys[i] - ys[i-1]) * k
    return ys[-1]


def jarak_sisi(th):
    """Jarak sudut ke sisi kiri/kanan (th = 0 atau pi)."""
    return abs((th + math.pi / 2) % math.pi - math.pi / 2)


def punggung_jahit(th):
    return 0.006 * math.exp(-(jarak_sisi(th) / 0.07) ** 2)


def pose_dipakai(jongkok=0.0, angkat=0.0, lutut=0.008, kerut=0.003, sx=0.0, sy=0.0):
    z_atas = PINGGANG_Z - jongkok
    z_bawah = LANTAI + angkat
    rx0, ry0 = BADAN_RX + 0.028, BADAN_RY + 0.030

    def titik(th, t, off=0.0):
        c, s = math.cos(th), math.sin(th)
        rx = interp(t, [0, .08, .45, .75, 1], [rx0+.008, rx0+.022, rx0+.026, rx0+.008, rx0])
        ry = interp(t, [0, .08, .45, .75, 1], [ry0+.008, ry0+.020, ry0+.014, ry0+.002, ry0])
        # lutut mendorong kain ke depan, sedikit ke samping
        g = math.exp(-((t - 0.48) / 0.2) ** 2)
        ry += lutut * g * max(0.0, -s)
        rx += lutut * g * 0.3
        # kerutan mendatar + lipatan tegak
        w = math.sin(math.pi * t)
        r = w * (kerut * math.sin(38 * t + 2.2 * math.sin(3 * th))
                 + 0.005 * math.sin(7 * th + 4 * t))
        r += punggung_jahit(th) + off
        x, y = (rx + r) * c, (ry + r) * s
        # kaki tidak boleh menembus: dorong keluar dari elips kaki
        ax, ay = KAKI_X + KAKI_R + CELAH, KAKI_DEPAN + CELAH
        d = math.hypot(x / ax, y / ay)
        if d < 1.0:
            x, y = x / d, y / d
        # bagian bawah bergoyang, mulut tetap di pinggang
        lag = (1 - t) ** 2
        x += sx * lag
        y += sy * lag
        z = z_bawah + t * (z_atas - z_bawah)
        atas = max(0.0, (t - 0.7) / 0.3) ** 2
        z += atas * (0.034 * math.exp(-(jarak_sisi(th) / 0.33) ** 2)  # ditarik tangan
                     - 0.012 * s * s)                                 # melorot alami
        return (x, y, max(z, LANTAI))

    titik.tinggi = z_atas - z_bawah
    return titik


def pose_lemas():
    H = 0.36

    def titik(th, t, off=0.0):
        c, s = math.cos(th), math.sin(th)
        r = interp(t, [0, .1, .35, .6, .85, 1], [.175, .192, .165, .150, .140, .150])
        w = math.sin(math.pi * t)
        r += w * (0.015 * math.sin(23 * t + 2 * th) + 0.012 * math.sin(5 * th + 7 * t))
        r += punggung_jahit(th) + off
        x = r * c + 0.085 * t ** 2
        y = r * s * (0.85 - 0.25 * t)
        z = LANTAI + H * t - t ** 3 * (0.075 * max(0.0, c) ** 2 + 0.02 * math.sin(3 * th))
        z -= 0.018 * w * math.sin(2 * th + 1) ** 2
        return (x, y, max(z, LANTAI))

    titik.tinggi = H
    return titik


def pose_tergeletak():
    L = 0.56

    def titik(th, t, off=0.0):
        c, s = math.cos(th), math.sin(th)
        lebar = interp(t, [0, .1, .5, .85, 1], [.175, .192, .180, .165, .175])
        tebal = interp(t, [0, .1, .45, .8, 1], [.022, .040, .024, .030, .048])
        w = math.sin(math.pi * t)
        kerut = 0.010 * w * math.sin(29 * t + 3 * c)
        x = -(lebar + punggung_jahit(th) + off + kerut * .5) * c
        y = -L / 2 + L * t + 0.018 * math.sin(3 * th) * t ** 3
        naik = max(0.0, s)
        z = LANTAI + naik * (2 * tebal + kerut) + off * (1 + s)
        return (x, y, max(z, LANTAI))

    titik.tinggi = L
    return titik


def buat_verts(titik):
    """Urutan verteks selalu sama, sehingga bisa dipakai untuk shape key."""
    V = []
    dasar = [titik(TAU * i / N, 0.0) for i in range(N)]
    pusat = tuple(sum(p[k] for p in dasar) / N for k in range(3))
    V.append(pusat)                                   # dasar rata
    for k in (0.34, 0.67):
        for p in dasar:
            V.append(tuple(pusat[j] + (p[j] - pusat[j]) * k for j in range(3)))
    for r in range(NT + 1):                           # dinding
        V += [titik(TAU * i / N, r / NT) for i in range(N)]
    dt = 0.052 / titik.tinggi                         # lipatan mulut keluar
    for turun, off, naik in ((1.0, .012, 0), (.75, .015, 0), (.2, .011, .004), (0, .001, .001)):
        for i in range(N):
            x, y, z = titik(TAU * i / N, 1 - dt * turun, off)
            V.append((x, y, z + naik))
    for sisi in (0.0, math.pi):                       # tusuk jahitan samping
        for k in range(16):
            t0 = 0.05 + k * 0.05
            for dth, t in ((-.045, t0), (.045, t0 + .012), (.045, t0 + .026), (-.045, t0 + .014)):
                V.append(titik(sisi + dth, t, 0.004))
    return V


def buat_faces():
    F, UV, MAT = [], [], []

    def grid(mulai, baris, v_list):
        for r in range(baris - 1):
            for i in range(N):
                a, j = mulai + r * N, (i + 1) % N
                F.append((a + i, a + j, a + N + j, a + N + i))
                u0, u1 = KELILING * i / N, KELILING * (i + 1) / N
                UV.append(((u0, v_list[r]), (u1, v_list[r]), (u1, v_list[r+1]), (u0, v_list[r+1])))
                MAT.append(0)

    for i in range(N):                                # tutup tengah dasar
        j = (i + 1) % N
        F.append((0, 1 + j, 1 + i))
        UV.append(((0, 0), (KELILING * (i + 1) / N, .06), (KELILING * i / N, .06)))
        MAT.append(0)
    v_badan = [.06, .12] + [.18 + 0.42 * r / NT for r in range(NT + 1)]
    grid(1, NT + 3, v_badan)
    lip = 1 + (NT + 3) * N
    grid(lip, 4, [.70, .712, .745, .76])
    q = lip + 4 * N
    for n in range(32):
        a = q + 4 * n
        F.append((a, a + 1, a + 2, a + 3))
        UV.append(((0, 0), (.01, 0), (.01, .01), (0, .01)))
        MAT.append(1)
    return F, UV, MAT


# ---------------- MATERIAL ----------------
def linear(rgb):
    return tuple((c / 255) ** 2.2 for c in rgb) + (1.0,)


def mat_GONI():
    m = bpy.data.materials.get("GONI")
    if m:
        return m
    m = bpy.data.materials.new("GONI")
    m.use_nodes = True
    nt = m.node_tree
    bsdf = nt.nodes.get("Principled BSDF")
    bsdf.inputs["Roughness"].default_value = 1.0
    bsdf.inputs["Specular IOR Level"].default_value = 0.05

    def M(op, a, b=None):
        n = nt.nodes.new("ShaderNodeMath")
        n.operation = op
        for idx, val in enumerate((a, b)):
            if val is None:
                continue
            if isinstance(val, (int, float)):
                n.inputs[idx].default_value = val
            else:
                nt.links.new(val, n.inputs[idx])
        return n.outputs[0]

    uv = nt.nodes.new("ShaderNodeUVMap")
    uv.uv_map = "UVMap"
    noise = nt.nodes.new("ShaderNodeTexNoise")
    noise.inputs["Scale"].default_value = 45.0
    nt.links.new(uv.outputs["UV"], noise.inputs["Vector"])
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(uv.outputs["UV"], sep.inputs[0])

    BENANG = 0.012                                    # lebar serat, perbesar bila berkedip
    goyah = M("MULTIPLY", M("SUBTRACT", noise.outputs["Fac"], 0.5), 0.6)
    u = M("ADD", M("DIVIDE", sep.outputs["X"], BENANG), goyah)
    v = M("ADD", M("DIVIDE", sep.outputs["Y"], BENANG), goyah)
    pilih = M("FLOORED_MODULO", M("ADD", M("FLOOR", u), M("FLOOR", v)), 2.0)
    tegak = M("SINE", M("MULTIPLY", M("FRACT", u), math.pi))
    datar = M("SINE", M("MULTIPLY", M("FRACT", v), math.pi))
    tinggi = M("ADD", M("MULTIPLY", tegak, pilih),
               M("MULTIPLY", datar, M("SUBTRACT", 1.0, pilih)))
    fac = M("ADD", M("MULTIPLY", tinggi, 0.75),
            M("MULTIPLY", noise.outputs["Fac"], 0.25))

    ramp = nt.nodes.new("ShaderNodeValToRGB")
    e = ramp.color_ramp.elements
    e[0].position, e[0].color = 0.15, linear((103, 80, 53))
    e[1].position, e[1].color = 0.90, linear((181, 151, 108))
    e.new(0.55).color = linear((157, 127, 87))
    nt.links.new(fac, ramp.inputs["Fac"])
    nt.links.new(ramp.outputs["Color"], bsdf.inputs["Base Color"])
    bump = nt.nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.6
    bump.inputs["Distance"].default_value = 0.004
    nt.links.new(tinggi, bump.inputs["Height"])
    nt.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])
    return m


def mat_polos(nama, rgb, outline=False):
    m = bpy.data.materials.get(nama)
    if m:
        return m
    m = bpy.data.materials.new(nama)
    m.use_nodes = True
    nt = m.node_tree
    em = nt.nodes.new("ShaderNodeEmission")
    em.inputs["Color"].default_value = linear(rgb)
    nt.links.new(em.outputs[0], nt.nodes.get("Material Output").inputs["Surface"])
    if outline:
        m.use_backface_culling = True
        if hasattr(m, "use_backface_culling_shadow"):
            m.use_backface_culling_shadow = True
    return m


# ---------------- OBJEK ----------------
def pasang_outline(ob):
    if USE_G_OUTLINE and G is not None and hasattr(G, "outline_of"):
        G.outline_of(ob)
        return
    ob.data.materials.append(mat_polos("GONI_OUTLINE", (48, 34, 22), outline=True))
    mod = ob.modifiers.new("outline", "SOLIDIFY")
    mod.thickness = TEBAL_OUTLINE
    mod.offset = 1.0
    mod.use_flip_normals = True
    mod.use_rim = False
    mod.material_offset = 2


def buat_karung(mode="dipakai", nama="karung_goni", lokasi=(0, 0, 0), parent=None):
    """mode: 'dipakai', 'lemas', atau 'tergeletak'."""
    basis = {"dipakai": pose_dipakai, "lemas": pose_lemas,
             "tergeletak": pose_tergeletak}[mode]()
    F, UV, MAT = buat_faces()
    me = bpy.data.meshes.new(nama)
    me.from_pydata(buat_verts(basis), [], F)
    me.materials.append(mat_GONI())
    me.materials.append(mat_polos("GONI_JAHIT", (92, 66, 40)))
    layer = me.uv_layers.new(name="UVMap")
    for poly, uvs, mi in zip(me.polygons, UV, MAT):
        poly.material_index = mi
        poly.use_smooth = True
        for li, uv in zip(poly.loop_indices, uvs):
            layer.data[li].uv = uv
    me.update()
    ob = bpy.data.objects.new(nama, me)
    bpy.context.collection.objects.link(ob)

    if mode == "dipakai":
        ob.shape_key_add(name="Basis", from_mix=False)
        keys = {
            "jongkok": pose_dipakai(jongkok=.07, lutut=.050, kerut=.013),
            "lompat": pose_dipakai(lutut=.065, kerut=.007),
            "goyang_x": pose_dipakai(sx=.022),
            "goyang_y": pose_dipakai(sy=.022),
        }
        for k, fn in keys.items():
            sk = ob.shape_key_add(name=k, from_mix=False)
            for p, co in zip(sk.data, buat_verts(fn)):
                p.co = co
            sk.slider_min = -1.0 if k.startswith("goyang") else 0.0

    pasang_outline(ob)
    ob.parent = parent
    ob.location = lokasi
    return ob


def titik_pegangan(jongkok=0.0, angkat=0.0):
    """Posisi tangan kiri & kanan (ruang lokal karung)."""
    fn = pose_dipakai(jongkok=jongkok, angkat=angkat)
    return fn(math.pi, 0.99, 0.014), fn(0.0, 0.99, 0.014)


def animasi_lompat(karung, root, mulai=1, jumlah=3, periode=24, tinggi=0.22, maju=0.35):
    """root = induk karakter DAN karung; telapak di z=TELAPAK_Z, berdiri di z=0."""
    kb = karung.data.shape_keys.key_blocks
    x0, y0, z0 = root.location
    # (frame, z, maju 0..1, jongkok, lompat, goyang_y)
    pola = [(0, 0, 0, 0, 0, 0), (4, 0, 0, 1, 0, 0), (8, .65, .2, 0, .5, .8),
            (12, 1, .5, 0, 1, 0), (16, .55, .8, 0, .6, -.7), (19, 0, 1, 1, 0, -.3),
            (22, 0, 1, .2, 0, .5)]
    for n in range(jumlah):
        for f, z, m, j, l, gy in pola:
            fr = mulai + n * periode + round(f * periode / 24)
            root.location = (x0, y0 - (n + m) * maju, z0 + z * tinggi)
            root.keyframe_insert("location", frame=fr)
            for nama, val in (("jongkok", j), ("lompat", l), ("goyang_y", gy),
                              ("goyang_x", gy * .35 * (-1) ** n)):
                kb[nama].value = val
                kb[nama].keyframe_insert("value", frame=fr)
    akhir = mulai + jumlah * periode          # diam: goyangan reda lalu jatuh alami
    for f, gy in ((0, .2), (5, -.35), (10, .18), (15, -.07), (20, 0)):
        for nama, val in (("jongkok", 0), ("lompat", 0), ("goyang_y", gy), ("goyang_x", 0)):
            kb[nama].value = val
            kb[nama].keyframe_insert("value", frame=akhir + f)


# ---------------- CONTOH ----------------
if __name__ == "__main__":
    MODE = "dipakai"        # "dipakai" | "lemas" | "tergeletak"
    karung = buat_karung(MODE)
    if MODE == "dipakai":
        print("Pegangan tangan (kiri, kanan):", titik_pegangan())
