"""Lengan bawah + tangan kanan pria dewasa (POV). Blender 4.5.x, tanpa aset eksternal."""
import math
import os
import sys

import bmesh
import bpy
from mathutils import Vector

# Selubung tangan anak (silinder elips) yang digenggam, dalam meter
ANAK_A = 0.027      # setengah lebar (searah jari dewasa)
ANAK_B = 0.013      # setengah tebal
ROLL_DERAJAT = 0.0  # putar pergelangan mengelilingi sumbu lengan


# ---------- material ----------
def _node_mat(nama):
    m = bpy.data.materials.get(nama)
    if m:
        bpy.data.materials.remove(m)
    m = bpy.data.materials.new(nama)
    m.use_nodes = True
    m.node_tree.nodes.clear()
    return m


def _mat_painterly(nama, gelap, tengah, terang, skala=38.0):
    m = _node_mat(nama)
    N, L = m.node_tree.nodes, m.node_tree.links
    out = N.new("ShaderNodeOutputMaterial")
    bsdf = N.new("ShaderNodeBsdfPrincipled")
    geo = N.new("ShaderNodeNewGeometry")
    noise = N.new("ShaderNodeTexNoise")
    ramp = N.new("ShaderNodeValToRGB")
    noise.inputs["Scale"].default_value = skala
    noise.inputs["Detail"].default_value = 3.0
    noise.inputs["Distortion"].default_value = 0.8
    el = ramp.color_ramp.elements
    el[0].position, el[0].color = 0.36, (*gelap, 1)
    el[1].position, el[1].color = 0.66, (*terang, 1)
    el.new(0.50).color = (*tengah, 1)
    bsdf.inputs["Roughness"].default_value = 0.82
    bsdf.inputs["Specular IOR Level"].default_value = 0.15
    L.new(geo.outputs["Position"], noise.inputs["Vector"])
    L.new(noise.outputs["Fac"], ramp.inputs["Fac"])
    L.new(ramp.outputs["Color"], bsdf.inputs["Base Color"])
    L.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    m.diffuse_color = (*tengah, 1)
    return m


def _mat_outline():
    m = _node_mat("POV_M_outline")
    N, L = m.node_tree.nodes, m.node_tree.links
    out = N.new("ShaderNodeOutputMaterial")
    mix = N.new("ShaderNodeMixShader")
    emi = N.new("ShaderNodeEmission")
    tr = N.new("ShaderNodeBsdfTransparent")
    geo = N.new("ShaderNodeNewGeometry")
    lp = N.new("ShaderNodeLightPath")
    inv = N.new("ShaderNodeMath")
    maks = N.new("ShaderNodeMath")
    emi.inputs["Color"].default_value = (0.012, 0.007, 0.005, 1)
    inv.operation = "SUBTRACT"
    inv.inputs[0].default_value = 1.0
    maks.operation = "MAXIMUM"
    L.new(lp.outputs["Is Camera Ray"], inv.inputs[1])
    L.new(geo.outputs["Backfacing"], maks.inputs[0])
    L.new(inv.outputs[0], maks.inputs[1])
    L.new(maks.outputs[0], mix.inputs["Fac"])
    L.new(emi.outputs[0], mix.inputs[1])
    L.new(tr.outputs[0], mix.inputs[2])
    L.new(mix.outputs[0], out.inputs["Surface"])
    m.use_backface_culling = True
    if hasattr(m, "use_backface_culling_shadow"):
        m.use_backface_culling_shadow = True
    return m


# ---------- geometri ----------
def _tabung(data, pusat, jari, samping, n=20, tutup=True):
    """Tambah tabung elips tertutup ke data=(verts, faces). jari = [(ra, rb), ...]."""
    verts, faces = data
    cincin, ref = [], samping.normalized()
    for i, (c, (ra, rb)) in enumerate(zip(pusat, jari)):
        T = (pusat[min(i + 1, len(pusat) - 1)] - pusat[max(i - 1, 0)]).normalized()
        ref = (ref - T * ref.dot(T)).normalized()
        cincin.append((c, ra, rb, ref.copy(), T.cross(ref).normalized(), T))
    if tutup:
        def kubah(k, arah):
            c, ra, rb, X, Y, T = k
            r = min(ra, rb)
            return [(c + T * arah * r * math.sin(a), ra * math.cos(a), rb * math.cos(a), X, Y, T)
                    for a in (math.radians(d) for d in (25, 50, 72, 86))]
        cincin = kubah(cincin[0], -1)[::-1] + cincin + kubah(cincin[-1], 1)
    awal = len(verts)
    for c, ra, rb, X, Y, _ in cincin:
        for j in range(n):
            a = 2 * math.pi * j / n
            verts.append(c + X * ra * math.cos(a) + Y * rb * math.sin(a))
    for i in range(len(cincin) - 1):
        for j in range(n):
            p, q = awal + i * n + j, awal + i * n + (j + 1) % n
            faces.append((p, q, q + n, p + n))
    faces.append(tuple(awal + j for j in reversed(range(n))))
    akhir = awal + (len(cincin) - 1) * n
    faces.append(tuple(akhir + j for j in range(n)))


def _objek(nama, data, mat, col, root, outline=None, tebal=0.0007, voxel=None):
    me = bpy.data.meshes.new(nama)
    me.from_pydata([tuple(v) for v in data[0]], [], data[1])
    me.update()
    bm = bmesh.new()
    bm.from_mesh(me)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(me)
    bm.free()
    for p in me.polygons:
        p.use_smooth = True
    me.materials.append(mat)
    ob = bpy.data.objects.new(nama, me)
    col.objects.link(ob)
    ob.parent = root
    if voxel:
        rm = ob.modifiers.new("satukan", "REMESH")
        rm.mode, rm.voxel_size, rm.use_smooth_shade = "VOXEL", voxel, True
        sm = ob.modifiers.new("halus", "SMOOTH")
        sm.factor, sm.iterations = 0.5, 4
    if outline:
        me.materials.append(outline)
        so = ob.modifiers.new("outline", "SOLIDIFY")
        so.thickness, so.offset = tebal, 1.0
        so.use_flip_normals, so.use_rim = True, False
        so.material_offset = 1
    return ob


def _sampel(titik, normal, d):
    """Titik, normal, tangen pada jarak d sepanjang polyline."""
    jalan = 0.0
    for i in range(len(titik) - 1):
        seg = titik[i + 1] - titik[i]
        p = seg.length
        if jalan + p >= d or i == len(titik) - 2:
            t = max(0.0, min(1.0, (d - jalan) / p))
            return titik[i].lerp(titik[i + 1], t), normal[i].lerp(normal[i + 1], t).normalized(), seg.normalized()
        jalan += p


def _panjang(titik):
    return sum((b - a).length for a, b in zip(titik, titik[1:]))


def _profil(t, kunci):
    for (a, va), (b, vb) in zip(kunci, kunci[1:]):
        if t <= b:
            return va + (vb - va) * (t - a) / (b - a)
    return kunci[-1][1]


# ---------- fungsi utama ----------
def buat_tangan_pov(titik_genggam=(0, 0, 0.75), arah_lengan=(-0.6, -1.0, -0.35)):
    col = bpy.data.collections.get("POV") or bpy.data.collections.new("POV")
    if col.name not in bpy.context.scene.collection.children:
        bpy.context.scene.collection.children.link(col)
    for ob in [o for o in col.objects if o.name.startswith("POV_")]:
        bpy.data.objects.remove(ob, do_unlink=True)

    A = Vector(arah_lengan).normalized()
    F = -A                                   # arah jari
    Z = Vector((0, 0, 1)) if abs(A.z) < 0.98 else Vector((0, 1, 0))
    U = (Z - F * Z.dot(F)).normalized()      # sisi punggung tangan anak
    S = F.cross(U).normalized()              # sisi ibu jari
    r = math.radians(ROLL_DERAJAT)
    S, U = S * math.cos(r) + U * math.sin(r), U * math.cos(r) - S * math.sin(r)

    def P(s, f, u):
        return S * s + F * f + U * u

    def keliling(t, d):
        """Titik sejajar berjarak d dari selubung tangan anak (dijamin tidak menembus)."""
        nf, nu = math.cos(t) / ANAK_A, math.sin(t) / ANAK_B
        p = math.hypot(nf, nu)
        nf, nu = nf / p, nu / p
        return ANAK_A * math.cos(t) + nf * d, ANAK_B * math.sin(t) + nu * d, nf, nu

    root = bpy.data.objects.new("POV_root", None)
    root.empty_display_size = 0.05
    root.location = Vector(titik_genggam)
    col.objects.link(root)

    kulit = _mat_painterly("POV_M_kulit", (0.25, 0.092, 0.042), (0.37, 0.150, 0.069), (0.49, 0.222, 0.110))
    lipat = _mat_painterly("POV_M_lipatan", (0.11, 0.038, 0.020), (0.14, 0.048, 0.025), (0.17, 0.062, 0.032))
    kuku = _mat_painterly("POV_M_kuku", (0.38, 0.17, 0.12), (0.47, 0.23, 0.16), (0.56, 0.30, 0.22), 90)
    kain = _mat_painterly("POV_M_lengan", (0.022, 0.029, 0.040), (0.036, 0.047, 0.063), (0.054, 0.068, 0.090), 22)
    manset = _mat_painterly("POV_M_manset", (0.012, 0.016, 0.024), (0.019, 0.025, 0.036), (0.029, 0.037, 0.052), 30)
    jahitan = _mat_painterly("POV_M_jahitan", (0.004, 0.005, 0.008), (0.006, 0.008, 0.012), (0.009, 0.011, 0.016))
    garis = _mat_outline()

    tangan = ([], [])
    semua, jejak = [], []

    # telapak (di bawah telapak anak) sampai pergelangan
    tel = [(-0.004, -0.115, -0.034, .0285, .021), (-0.004, -0.088, -0.034, .0300, .020),
           (-0.004, -0.066, -0.034, .0405, .019), (-0.005, -0.044, -0.032, .0495, .016),
           (-0.005, -0.022, -0.030, .0525, .0135), (-0.005, -0.006, -0.029, .0500, .012)]
    _tabung(tangan, [P(*t[:3]) for t in tel], [t[3:] for t in tel], S, n=32)
    # pangkal ibu jari (thenar)
    _tabung(tangan, [P(.012, -.080, -.034), P(.033, -.062, -.032), P(.047, -.048, -.025)],
            [(.016, .016), (.022, .018), (.016, .015)], U)

    # 4 jari: (s, panjang dari buku jari, radius)
    dasar = 0.024  # bagian pangkal yang tertanam di telapak
    for s, L, rad in ((.034, .087, .0116), (.0075, .094, .0121), (-.019, .089, .0115), (-.044, .072, .0101)):
        kunci = ((0, 1.0), (.25, .93), (.45, 1.05), (.58, .90), (.73, .98), (.85, .86), (1, .80))

        def jari_di(jarak):
            return rad * _profil(max(0.0, min(1.0, (jarak - dasar) / L)), kunci)

        ttk = [P(s, -dasar, -(ANAK_B + rad + 0.0012))]
        nor = [-U]
        for i in range(0, 241):
            f0, u0, nf, nu = keliling(math.radians(-90 + i), jari_di(_panjang(ttk)) + 0.0012)
            ttk.append(P(s, f0, u0))
            nor.append((F * nf + U * nu).normalized())
            if _panjang(ttk) >= dasar + L:
                break
        total = _panjang(ttk)
        pusat, ukur = [], []
        for i in range(45):
            jarak = i / 44 * total
            pusat.append(_sampel(ttk, nor, jarak)[0])
            ukur.append((jari_di(jarak),) * 2)
        _tabung(tangan, pusat, ukur, S)
        ruas = [(dasar + x * L, jari_di(dasar + x * L)) for x in (.45, .73)]
        jejak.append((ttk, nor, ruas, (total - .0075, jari_di(total - .0075)), .0090, .0074))

    # ibu jari: keluar dari sisi, naik lewat tepi dekat ke punggung tangan anak
    rad = .0138
    kunci = ((0, 1.15), (.35, 1.0), (.62, 1.05), (.75, .90), (1, .84))
    ttk = [P(.030, -.066, -.032), P(.051, -.056, -.026), P(.058, -.048, -.012)]
    nor = [(S - U).normalized(), S.copy(), (S - F).normalized()]
    for i in range(13):
        k = i / 12
        f0, u0, nf, nu = keliling(math.radians(180 - 62 * k), rad * _profil(.45 + .55 * k, kunci) + 0.0015)
        ttk.append(P(.054 - .021 * k, f0, u0))
        nor.append((F * nf + U * nu).normalized())
    total = _panjang(ttk)
    pusat = [_sampel(ttk, nor, i / 36 * total)[0] for i in range(37)]
    _tabung(tangan, pusat, [(rad * _profil(i / 36, kunci),) * 2 for i in range(37)], S)
    ruas = [(.68 * total, rad * _profil(.68, kunci))]
    jejak.append((ttk, nor, ruas, (total - .0085, rad * _profil(1 - .0085 / total, kunci)), .0105, .0089))

    semua.append(_objek("POV_tangan", tangan, kulit, col, root, garis, voxel=0.0011, tebal=0.0009))

    for n_jari, (ttk, nor, ruas, (pos, rad_kuku), pj, lb) in enumerate(jejak):
        nama = ("telunjuk", "tengah", "manis", "kelingking", "jempol")[n_jari]
        # garis lipatan ruas
        for k, (jarak, rad_ruas) in enumerate(ruas):
            c, N, T = _sampel(ttk, nor, jarak)
            N = (N - T * N.dot(T)).normalized()
            X = T.cross(N).normalized()
            rr = rad_ruas - 0.0001
            busur = [c + (N * math.cos(a) + X * math.sin(a)) * rr
                     for a in (math.radians(-65 + 13 * i) for i in range(11))]
            d = ([], [])
            _tabung(d, busur, [(.0002 + .00058 * math.sin(math.pi * i / 10),) * 2 for i in range(11)], T, n=8)
            semua.append(_objek(f"POV_lipatan_{nama}_{k}", d, lipat, col, root))
        # kuku: elipsoid pipih menempel di sisi luar ruas ujung
        c, N, T = _sampel(ttk, nor, pos)
        N = (N - T * N.dot(T)).normalized()
        X = T.cross(N).normalized()
        c = c + N * (rad_kuku - 0.0007)
        d = ([], [])
        m, n = 10, 20
        for i in range(1, m):
            a = math.pi * i / m
            for j in range(n):
                b = 2 * math.pi * j / n
                d[0].append(c - T * pj * math.cos(a) + X * lb * math.sin(a) * math.cos(b)
                            + N * .0026 * math.sin(a) * math.sin(b))
        d[0].extend([c - T * pj, c + T * pj])
        for i in range(m - 2):
            for j in range(n):
                p, q = i * n + j, i * n + (j + 1) % n
                d[1].append((p, q, q + n, p + n))
        for j in range(n):
            d[1].append((len(d[0]) - 2, (j + 1) % n, j))
            d[1].append((len(d[0]) - 1, (m - 2) * n + j, (m - 2) * n + (j + 1) % n))
        semua.append(_objek(f"POV_kuku_{nama}", d, kuku, col, root, garis, tebal=0.0005))

    # lengan baju: meruncing, oval, berlipat, sedikit menekuk di siku
    lipatan = (  # (jarak dari manset, tinggi, kemiringan, fase)
        (.016, .0022, .004, 0.3), (.034, .0030, .009, 2.1), (.060, .0020, .012, 4.0),
        (.140, .0016, .014, 1.2), (.226, .0030, .012, 5.1), (.250, .0038, .016, 2.6),
        (.276, .0034, .010, 0.4), (.345, .0022, .018, 3.5))

    def pusat_lengan(j):
        tekuk = max(0.0, j - .23)
        turun = .005 * math.sin(math.pi * min(j / .23, 1)) + .30 * tekuk
        return P(-.004 - .10 * tekuk, -.108 - j, -.034 - turun)

    def kulit_baju(j, a, angkat=0.0):
        lebar = _profil(j, ((0, .0325), (.05, .035), (.12, .040), (.19, .043), (.26, .040), (.34, .043), (.46, .044)))
        naik = 0.0
        for pos, amp, miring, fase in lipatan:
            x = j - pos - miring * math.cos(a + fase)
            kuat = .65 + .35 * math.sin(a + fase * .7)
            naik += amp * kuat * (math.exp(-(x / .0065) ** 2) - .55 * math.exp(-((x - .010) / .0065) ** 2))
        rr = lebar + naik + angkat
        return pusat_lengan(j) + S * (rr * math.cos(a)) + U * ((rr * .83 + naik * .12) * math.sin(a))

    d = ([], [])
    nj, na = 160, 48
    for i in range(nj + 1):
        for k in range(na):
            d[0].append(kulit_baju(.46 * i / nj, 2 * math.pi * k / na))
    for i in range(nj):
        for k in range(na):
            a0, a1 = i * na + k, i * na + (k + 1) % na
            d[1].append((a0, a1, a1 + na, a0 + na))
    d[1].append(tuple(range(na)))
    d[1].append(tuple(nj * na + k for k in range(na)))
    semua.append(_objek("POV_lengan_baju", d, kain, col, root, garis, tebal=0.0012))

    # garis bayangan di lembah lipatan (sisi yang terlihat)
    for n_lip, (pos, amp, miring, fase) in enumerate(lipatan):
        awal = 20 + 25 * (n_lip % 3)
        rentang = 95 + 15 * (n_lip % 2)
        titik = []
        for i in range(21):
            a = math.radians(awal + rentang * i / 20)
            titik.append(kulit_baju(pos + .0095 + miring * math.cos(a + fase), a, 0.0002))
        d = ([], [])
        _tabung(d, titik, [(.0002 + .0008 * math.sin(math.pi * i / 20),) * 2 for i in range(21)], F, n=8)
        semua.append(_objek(f"POV_lipatan_baju_{n_lip}", d, jahitan, col, root))

    # manset di pergelangan (diameter luar +/- 6,7 x 5,7 cm) dan jahitannya
    def oval(f, lebar, tinggi):
        return [P(-.004 + lebar * math.cos(a), f, -.034 + tinggi * math.sin(a))
                for a in (2 * math.pi * k / 48 for k in range(49))]

    d = ([], [])
    profil = ((-.092, .0300, .0232), (-.088, .0330, .0274), (-.090, .0342, .0286),
              (-.107, .0340, .0284), (-.111, .0355, .0298), (-.114, .0325, .0270))
    _tabung(d, [P(-.004, f, -.034) for f, _, _ in profil], [(a, b) for _, a, b in profil], S, n=48, tutup=False)
    semua.append(_objek("POV_manset", d, manset, col, root, garis, tebal=0.0011))
    d = ([], [])
    cincin = oval(-.105, .0344, .0288)
    _tabung(d, cincin, [(.0005, .0005)] * len(cincin), F, n=6)
    semua.append(_objek("POV_jahitan", d, jahitan, col, root))

    bpy.context.view_layer.update()
    return {"root": root, "semua": semua}


# ---------- uji mandiri ----------
def _uji():
    for ob in list(bpy.data.objects):
        bpy.data.objects.remove(ob, do_unlink=True)
    sc = bpy.context.scene
    titik = Vector((0, 0, 0.75))
    hasil = buat_tangan_pov(titik)

    # proxy tangan anak (hanya untuk cek posisi, bukan bagian aset)
    A = Vector((-0.6, -1.0, -0.35)).normalized()
    U = (Vector((0, 0, 1)) + A * -A.z).normalized()
    S = (-A).cross(U).normalized()
    d = ([], [])
    _tabung(d, [titik + S * s for s in (-.045, 0, .06, .13)],
            [(ANAK_A * .9, ANAK_B * .9), (ANAK_A, ANAK_B), (ANAK_A * .8, ANAK_B), (.022, .018)], -A, n=28)
    me = bpy.data.meshes.new("UJI_anak")
    me.from_pydata([tuple(v) for v in d[0]], [], d[1])
    for p in me.polygons:
        p.use_smooth = True
    me.materials.append(_mat_painterly("UJI_M", (.45, .2, .11), (.55, .27, .16), (.65, .34, .21)))
    sc.collection.objects.link(bpy.data.objects.new("UJI_anak", me))

    cam = bpy.data.objects.new("UJI_kamera", bpy.data.cameras.new("UJI_kamera"))
    cam.location = titik + Vector((0.0, -0.30, 0.29))
    cam.rotation_euler = (titik + Vector((-0.035, -0.035, 0)) - cam.location).to_track_quat("-Z", "Y").to_euler()
    cam.data.lens = 40
    sc.collection.objects.link(cam)
    sc.camera = cam

    sun = bpy.data.objects.new("UJI_matahari", bpy.data.lights.new("UJI_matahari", "SUN"))
    sun.data.energy, sun.data.angle = 3.2, 0.3
    sun.rotation_euler = (math.radians(25), math.radians(30), 0)
    sc.collection.objects.link(sun)
    sc.world = sc.world or bpy.data.worlds.new("UJI_dunia")
    sc.world.use_nodes = True
    bg = sc.world.node_tree.nodes["Background"]
    bg.inputs["Color"].default_value = (0.16, 0.19, 0.23, 1)
    bg.inputs["Strength"].default_value = 0.8

    sc.render.engine = "CYCLES"
    sc.cycles.samples = 48
    sc.cycles.transparent_max_bounces = 24
    sc.view_settings.view_transform = "Standard"
    sc.render.resolution_x, sc.render.resolution_y = 1280, 720
    print("OK:", len(hasil["semua"]), "objek POV")
    if "--render" in sys.argv:
        sc.render.filepath = os.path.abspath("uji_tangan_pov.png")
        bpy.ops.render.render(write_still=True)


if __name__ == "__main__":
    _uji()
