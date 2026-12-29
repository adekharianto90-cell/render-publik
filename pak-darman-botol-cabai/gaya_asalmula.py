# gaya_asalmula.py — restyle desa-tetap menjadi gaya video Asal Mula
# Referensi pengguna 18 Des 2026: https://youtube.com/shorts/K5e7VHo-G10
# Jalankan: blender -b desa_realistis.blend --python gaya_asalmula.py
# Hasil: desa_gaya_asalmula.blend (file asli TIDAK ditimpa).
# Karakter: kepala bulat sangat besar wajah putih glowing garis tepi
# hitam TIPIS (standar 22 Des 2026 21:19 WIB, perintah pengguna
# "Terapkan untuk semua karakter"; sebelumnya outline tebal),
# badan kecil baju motif, lengan+kaki stick hitam. Rig = hierarki Empty
# (root > badan/kepala/lengan_kiri/kanan/kaki_kiri/kanan) yang bisa
# di-keyframe; fungsi pose_* di bawah mengatur rotasi pivot + ekspresi.
import bpy, math, os, re
from mathutils import Vector

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "desa_gaya_asalmula.blend")
RESIDENTS = ["rahmat","sari","darto","yati","budi","wati","lastri","slamet",
             "lurah","agus","haji","rina","joko"]

# ---------- material prosedural gaya referensi ----------
def C(c):  # palet ditulis sRGB, Blender butuh linear
    return tuple(v**2.2 for v in c)
def mat(name, color, rough=0.85):
    color = C(color)
    m = bpy.data.materials.get(name) or bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree; nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Base Color"].default_value = (*color, 1)
    bsdf.inputs["Roughness"].default_value = rough
    nt.links.new(bsdf.outputs[0], out.inputs[0])
    m.diffuse_color = (*color, 1)
    return m

def mat_noise(name, c1, c2, scale=3.0, rough=0.95):
    """Warna dasar + bercak noise halus (tanah/dinding/aspal referensi).
    Koordinat posisi dunia agar skala tekstur seragam di semua objek."""
    m = mat(name, c1, rough); nt = m.node_tree
    bsdf = [n for n in nt.nodes if n.type=='BSDF_PRINCIPLED'][0]
    tc = nt.nodes.new("ShaderNodeNewGeometry")
    mp = nt.nodes.new("ShaderNodeMapping"); mp.inputs["Scale"].default_value=(scale,scale,scale)
    nz = nt.nodes.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value=2.0
    nz.inputs["Detail"].default_value=4.0; nz.inputs["Roughness"].default_value=0.75
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].position=0.25; ramp.color_ramp.elements[0].color=(*C(c1),1)
    ramp.color_ramp.elements[1].position=0.75; ramp.color_ramp.elements[1].color=(*C(c2),1)
    bump = nt.nodes.new("ShaderNodeBump"); bump.inputs["Strength"].default_value=0.35
    bump.inputs["Distance"].default_value=0.03
    nt.links.new(tc.outputs["Position"], mp.inputs[0]); nt.links.new(mp.outputs[0], nz.inputs[0])
    nt.links.new(nz.outputs["Fac"], ramp.inputs[0]); nt.links.new(ramp.outputs[0], bsdf.inputs["Base Color"])
    nt.links.new(nz.outputs["Fac"], bump.inputs["Height"]); nt.links.new(bump.outputs[0], bsdf.inputs["Normal"])
    return m

def mat_grain(name, big, grain, dot, grain_scale=26.0, dot_scale=17.0, mix_fac=0.62):
    """Permukaan BERBUTIR seperti referensi: bercak besar halus + butiran
    kecil kontras per butir + bintik + bump kasar. Koordinat posisi dunia
    agar skala seragam di semua objek (aspal/tanah/rumput)."""
    m = mat(name, big[1][1], 0.97); nt = m.node_tree
    bsdf = [n for n in nt.nodes if n.type=='BSDF_PRINCIPLED'][0]
    geo = nt.nodes.new("ShaderNodeNewGeometry")
    def mapped(scale):
        mp = nt.nodes.new("ShaderNodeMapping")
        mp.inputs["Scale"].default_value = (scale,scale,scale)
        nt.links.new(geo.outputs["Position"], mp.inputs[0])
        return mp
    def ramp_of(stops):
        r = nt.nodes.new("ShaderNodeValToRGB")
        els = r.color_ramp.elements
        els[0].position, els[0].color = stops[0][0], (*C(stops[0][1]),1)
        els[1].position, els[1].color = stops[-1][0], (*C(stops[-1][1]),1)
        for pos,col in stops[1:-1]:
            e = els.new(pos); e.color = (*C(col),1)
        return r
    # 1) bercak besar: variasi hangat pelan agar tidak rata karpet
    nz_big = nt.nodes.new("ShaderNodeTexNoise")
    nz_big.inputs["Scale"].default_value=1.0; nz_big.inputs["Detail"].default_value=3.0
    nz_big.inputs["Roughness"].default_value=0.8
    nt.links.new(mapped(0.45).outputs[0], nz_big.inputs[0])
    ramp_big = ramp_of(big)
    nt.links.new(nz_big.outputs["Fac"], ramp_big.inputs[0])
    # 2) butiran kerikil: noise frekuensi tinggi, ramp tajam = per butir
    #    warna beda (gelap cokelat / terang krem / abu hangat)
    nz_grain = nt.nodes.new("ShaderNodeTexNoise")
    nz_grain.inputs["Scale"].default_value=1.0; nz_grain.inputs["Detail"].default_value=2.0
    nz_grain.inputs["Roughness"].default_value=0.55
    nt.links.new(mapped(grain_scale).outputs[0], nz_grain.inputs[0])
    ramp_grain = ramp_of(grain)
    nt.links.new(nz_grain.outputs["Fac"], ramp_grain.inputs[0])
    mix1 = nt.nodes.new("ShaderNodeMixRGB"); mix1.blend_type='MIX'
    mix1.inputs["Fac"].default_value=mix_fac
    nt.links.new(ramp_big.outputs[0], mix1.inputs["Color1"])
    nt.links.new(ramp_grain.outputs[0], mix1.inputs["Color2"])
    # 3) bintik kerikil terang (voronoi titik kecil) + bintik gelap
    vor = nt.nodes.new("ShaderNodeTexVoronoi"); vor.feature='F1'
    vor.inputs["Scale"].default_value=1.0; vor.inputs["Randomness"].default_value=1.0
    nt.links.new(mapped(dot_scale).outputs[0], vor.inputs[0])
    ramp_dot = ramp_of([(0.0,dot),(0.16,dot),(0.30,grain[0][1])])
    nt.links.new(vor.outputs["Distance"], ramp_dot.inputs[0])
    # masker bintik: hanya dekat pusat sel voronoi
    ramp_mask = nt.nodes.new("ShaderNodeValToRGB")
    ramp_mask.color_ramp.elements[0].position=0.045
    ramp_mask.color_ramp.elements[0].color=(1,1,1,1)
    ramp_mask.color_ramp.elements[1].position=0.13
    ramp_mask.color_ramp.elements[1].color=(0,0,0,1)
    nt.links.new(vor.outputs["Distance"], ramp_mask.inputs[0])
    mix2 = nt.nodes.new("ShaderNodeMixRGB"); mix2.blend_type='MIX'
    nt.links.new(ramp_mask.outputs[0], mix2.inputs["Fac"])
    nt.links.new(mix1.outputs[0], mix2.inputs["Color1"])
    nt.links.new(ramp_dot.outputs[0], mix2.inputs["Color2"])
    nt.links.new(mix2.outputs[0], bsdf.inputs["Base Color"])
    # bump kasar dari butiran + voronoi
    bump = nt.nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value=0.85; bump.inputs["Distance"].default_value=0.02
    nt.links.new(nz_grain.outputs["Fac"], bump.inputs["Height"])
    nt.links.new(bump.outputs[0], bsdf.inputs["Normal"])
    return m

def mat_asphalt():
    # koreksi pengguna 18 Des: aspal HITAM (bukan cokelat kemerahan) —
    # hitam keabu-abuan alami berbutir, variasi abu terang-gelap per butir
    return mat_grain("AM_AspalBerbutir",
        [(0.20,(0.13,0.13,0.14)),(0.55,(0.19,0.19,0.20)),(0.85,(0.26,0.26,0.27))],
        [(0.28,(0.08,0.08,0.09)),(0.47,(0.20,0.20,0.21)),(0.62,(0.38,0.38,0.39)),(0.80,(0.15,0.15,0.16))],
        (0.45,0.45,0.46), mix_fac=0.55)
def mat_soil():
    # tanah halaman: sedikit lebih gelap/merah dari aspal, butir pasir-kerikil
    return mat_grain("AM_TanahBerbutir",
        [(0.20,(0.52,0.35,0.25)),(0.55,(0.60,0.42,0.31)),(0.85,(0.67,0.48,0.36))],
        [(0.28,(0.38,0.26,0.19)),(0.47,(0.57,0.40,0.30)),(0.62,(0.74,0.58,0.45)),(0.80,(0.50,0.36,0.27))],
        (0.71,0.57,0.45), grain_scale=22.0, dot_scale=14.0)
def mat_path():
    # setapak: lebih terang berpasir dari tanah halaman
    return mat_grain("AM_SetapakBerpasir",
        [(0.20,(0.60,0.45,0.33)),(0.55,(0.68,0.52,0.40)),(0.85,(0.74,0.59,0.46))],
        [(0.28,(0.45,0.33,0.25)),(0.47,(0.64,0.49,0.38)),(0.62,(0.81,0.68,0.55)),(0.80,(0.57,0.44,0.34))],
        (0.77,0.65,0.53), grain_scale=24.0, dot_scale=15.0)
def mat_bund():
    # pematang sawah: cokelat gelap lembap
    return mat_grain("AM_PematangLembap",
        [(0.20,(0.36,0.26,0.18)),(0.55,(0.44,0.32,0.23)),(0.85,(0.51,0.38,0.28))],
        [(0.28,(0.28,0.20,0.14)),(0.47,(0.43,0.31,0.23)),(0.62,(0.58,0.44,0.33)),(0.80,(0.38,0.28,0.20))],
        (0.54,0.43,0.33), grain_scale=20.0, dot_scale=12.0, mix_fac=0.55)
def mat_grass():
    # rumput hijau alami desaturasi, butiran helai hijau-kuning tipis
    return mat_grain("AM_RumputBertekstur",
        [(0.20,(0.22,0.34,0.18)),(0.55,(0.29,0.42,0.22)),(0.85,(0.36,0.48,0.26))],
        [(0.28,(0.16,0.28,0.14)),(0.47,(0.28,0.42,0.21)),(0.62,(0.45,0.55,0.28)),(0.80,(0.24,0.36,0.19))],
        (0.45,0.51,0.27), grain_scale=34.0, dot_scale=22.0, mix_fac=0.70)

def mat_garis(name="AM_GarisTepiKusam"):
    """Garis tepi putih agak kusam + ikut kasar berbutir, tidak menyala."""
    m = mat(name, (0.80,0.78,0.72), 0.95); nt = m.node_tree
    bsdf = [n for n in nt.nodes if n.type=='BSDF_PRINCIPLED'][0]
    geo = nt.nodes.new("ShaderNodeNewGeometry")
    mp = nt.nodes.new("ShaderNodeMapping"); mp.inputs["Scale"].default_value=(22,22,22)
    nz = nt.nodes.new("ShaderNodeTexNoise")
    nz.inputs["Scale"].default_value=1.0; nz.inputs["Detail"].default_value=2.0
    nz.inputs["Roughness"].default_value=0.6
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].position=0.30
    ramp.color_ramp.elements[0].color=(*C((0.62,0.56,0.48)),1)
    ramp.color_ramp.elements[1].position=0.72
    ramp.color_ramp.elements[1].color=(*C((0.84,0.82,0.76)),1)
    bump = nt.nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value=0.7; bump.inputs["Distance"].default_value=0.015
    nt.links.new(geo.outputs["Position"], mp.inputs[0]); nt.links.new(mp.outputs[0], nz.inputs[0])
    nt.links.new(nz.outputs["Fac"], ramp.inputs[0]); nt.links.new(ramp.outputs[0], bsdf.inputs["Base Color"])
    nt.links.new(nz.outputs["Fac"], bump.inputs["Height"]); nt.links.new(bump.outputs[0], bsdf.inputs["Normal"])
    return m

def mat_marka(name="AM_MarkaKuningKusam"):
    """Marka tengah kuning putus-putus di atas aspal hitam: kuning kusam
    ikut kasar berbutir, tidak menyala."""
    m = mat(name, (0.78,0.60,0.16), 0.95); nt = m.node_tree
    bsdf = [n for n in nt.nodes if n.type=='BSDF_PRINCIPLED'][0]
    geo = nt.nodes.new("ShaderNodeNewGeometry")
    mp = nt.nodes.new("ShaderNodeMapping"); mp.inputs["Scale"].default_value=(22,22,22)
    nz = nt.nodes.new("ShaderNodeTexNoise")
    nz.inputs["Scale"].default_value=1.0; nz.inputs["Detail"].default_value=2.0
    nz.inputs["Roughness"].default_value=0.6
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].position=0.30
    ramp.color_ramp.elements[0].color=(*C((0.45,0.35,0.12)),1)
    ramp.color_ramp.elements[1].position=0.72
    ramp.color_ramp.elements[1].color=(*C((0.82,0.64,0.18)),1)
    bump = nt.nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value=0.7; bump.inputs["Distance"].default_value=0.015
    nt.links.new(geo.outputs["Position"], mp.inputs[0]); nt.links.new(mp.outputs[0], nz.inputs[0])
    nt.links.new(nz.outputs["Fac"], ramp.inputs[0]); nt.links.new(ramp.outputs[0], bsdf.inputs["Base Color"])
    nt.links.new(nz.outputs["Fac"], bump.inputs["Height"]); nt.links.new(bump.outputs[0], bsdf.inputs["Normal"])
    return m

def mat_brick(name, c1, c2, mortar, scale=2.2, bw=0.45, rh=0.16):
    """Genteng/bata: pola bata prosedural terakota seperti referensi."""
    m = mat(name, c1, 0.9); nt = m.node_tree
    bsdf = [n for n in nt.nodes if n.type=='BSDF_PRINCIPLED'][0]
    tc = nt.nodes.new("ShaderNodeNewGeometry")
    mp = nt.nodes.new("ShaderNodeMapping"); mp.inputs["Scale"].default_value=(scale,scale,scale)
    br = nt.nodes.new("ShaderNodeTexBrick")
    br.inputs["Color1"].default_value=(*C(c1),1); br.inputs["Color2"].default_value=(*C(c2),1)
    br.inputs["Mortar"].default_value=(*C(mortar),1)
    br.inputs["Scale"].default_value=1.0; br.inputs["Mortar Size"].default_value=0.035
    br.inputs["Mortar Smooth"].default_value=0.0
    br.inputs["Bias"].default_value=-0.35
    br.inputs["Brick Width"].default_value=bw; br.inputs["Row Height"].default_value=rh
    bump = nt.nodes.new("ShaderNodeBump"); bump.inputs["Strength"].default_value=0.9
    bump.inputs["Distance"].default_value=0.04
    nt.links.new(tc.outputs["Position"], mp.inputs[0]); nt.links.new(mp.outputs[0], br.inputs[0])
    nt.links.new(br.outputs["Color"], bsdf.inputs["Base Color"])
    nt.links.new(br.outputs["Fac"], bump.inputs["Height"]); nt.links.new(bump.outputs[0], bsdf.inputs["Normal"])
    return m

def mat_pattern(name, c1, c2, kind="kotak"):
    """Motif baju: kotak / garis / titik seperti baju karakter referensi."""
    m = mat(name, c1, 0.9); nt = m.node_tree
    bsdf = [n for n in nt.nodes if n.type=='BSDF_PRINCIPLED'][0]
    tc = nt.nodes.new("ShaderNodeTexCoord")
    mp = nt.nodes.new("ShaderNodeMapping"); mp.inputs["Scale"].default_value=(6,6,6)
    if kind=="garis":
        tex = nt.nodes.new("ShaderNodeTexWave"); tex.wave_type='BANDS'
        tex.inputs["Scale"].default_value=2.2; tex.inputs["Distortion"].default_value=0.0
        fac = tex.outputs["Fac"]
    elif kind=="titik":
        tex = nt.nodes.new("ShaderNodeTexVoronoi"); tex.feature='DISTANCE_TO_EDGE'
        tex.inputs["Scale"].default_value=2.6; fac = tex.outputs["Distance"]
    else:
        tex = nt.nodes.new("ShaderNodeTexChecker")
        tex.inputs["Color1"].default_value=(*C(c1),1); tex.inputs["Color2"].default_value=(*C(c2),1)
        tex.inputs["Scale"].default_value=1.7; fac=None
    nt.links.new(tc.outputs["Object"], mp.inputs[0]); nt.links.new(mp.outputs[0], tex.inputs[0])
    if fac is not None:
        ramp = nt.nodes.new("ShaderNodeValToRGB")
        ramp.color_ramp.elements[0].position=0.35; ramp.color_ramp.elements[0].color=(*C(c1),1)
        ramp.color_ramp.elements[1].position=0.65; ramp.color_ramp.elements[1].color=(*C(c2),1)
        nt.links.new(fac, ramp.inputs[0]); nt.links.new(ramp.outputs[0], bsdf.inputs["Base Color"])
    else:
        nt.links.new(tex.outputs["Color"], bsdf.inputs["Base Color"])
    return m

# Sarung bermotif JELAS (perintah Yang Mulia 20 Des 18:35 WIB
# "Sarung nya kasih motif"): motif skala BESAR kontras tinggi supaya
# terbaca di still/video, bukan titik halus yang terlihat polos.
# Tiga keluarga motif bergantian antarpenduduk: kotak (plaid),
# garis (stripes), batik (bintik kawung/diamond). Warna dasar
# identitas lama dipertahankan bila ada (rok/sarung lama), aksen
# dipilih kontras (emas/krem/kuning) agar motifnya menonjol.
SARUNG_PALET = [
    ((0.14,0.26,0.58),(0.98,0.78,0.25),"kotak"),   # biru tua + emas
    ((0.52,0.14,0.18),(0.97,0.88,0.70),"garis"),   # marun + krem
    ((0.08,0.45,0.45),(0.98,0.82,0.28),"batik"),   # teal + kuning
    ((0.42,0.20,0.55),(0.98,0.58,0.20),"kotak"),   # ungu + oranye
    ((0.14,0.42,0.24),(0.96,0.90,0.68),"garis"),   # hijau + krem
    ((0.45,0.26,0.14),(0.98,0.80,0.38),"batik"),   # coklat + emas
    ((0.70,0.18,0.16),(0.98,0.90,0.72),"kotak"),   # merah + krem
    ((0.20,0.24,0.55),(0.98,0.62,0.72),"garis"),   # indigo + pink
    ((0.38,0.45,0.16),(0.98,0.85,0.35),"batik"),   # olive + kuning
    ((0.48,0.20,0.42),(0.65,0.92,0.78),"kotak"),   # plum + mint
]
SARUNG_KHUSUS = {
    "pak_joyo":   ((0.16,0.30,0.60),(0.98,0.78,0.25),"kotak"),
    "bu_mira":    ((0.48,0.20,0.42),(0.98,0.80,0.30),"batik"),
    "darto":      ((0.12,0.42,0.30),(0.98,0.85,0.45),"garis"),
    "mbah_karto": ((0.52,0.14,0.18),(0.97,0.88,0.70),"kotak"),
    "anak_ngaji1":((0.14,0.42,0.24),(0.96,0.90,0.68),"garis"),
    "haji":       ((0.92,0.90,0.84),(0.16,0.30,0.60),"garis"),
}
def sarung_style(name, base=None, accent=None, kind=None):
    """(dasar, aksen, motif) deterministik per nama penduduk."""
    if name in SARUNG_KHUSUS:
        b, a, k = SARUNG_KHUSUS[name]
    else:
        b, a, k = SARUNG_PALET[sum(name.encode()) % len(SARUNG_PALET)]
    return (base or b, accent or a, kind or k)

def mat_sarung(name, base, accent, kind="kotak"):
    """Material sarung motif besar kontras: kotak/garis/batik.

    Koordinat Object (mesh sarung ~0,63 x 0,38 m) diskala ~2,4
    sehingga satu sel motif ~7-9 cm: terbaca jelas di medium shot.
    Lapisan kedua garis tipis krem menambah kesan tenun/batik."""
    m = mat(name, base, 0.92); nt = m.node_tree
    bsdf = [n for n in nt.nodes if n.type=='BSDF_PRINCIPLED'][0]
    tc = nt.nodes.new("ShaderNodeTexCoord")
    mp = nt.nodes.new("ShaderNodeMapping")
    mp.inputs["Scale"].default_value = (2.4, 2.4, 2.4)
    nt.links.new(tc.outputs["Object"], mp.inputs[0])
    if kind == "garis":
        tex = nt.nodes.new("ShaderNodeTexWave"); tex.wave_type = 'BANDS'
        tex.bands_direction = 'X'
        tex.inputs["Scale"].default_value = 2.6
        tex.inputs["Distortion"].default_value = 0.0
        tex.inputs["Detail"].default_value = 0.0
        ramp = nt.nodes.new("ShaderNodeValToRGB")
        ramp.color_ramp.elements[0].position = 0.42
        ramp.color_ramp.elements[0].color = (*C(base), 1)
        ramp.color_ramp.elements[1].position = 0.58
        ramp.color_ramp.elements[1].color = (*C(accent), 1)
        nt.links.new(mp.outputs[0], tex.inputs[0])
        nt.links.new(tex.outputs["Fac"], ramp.inputs[0])
        nt.links.new(ramp.outputs[0], bsdf.inputs["Base Color"])
    elif kind == "batik":
        # bintik kawung: jarak ke tepi sel voronoi -> lingkaran aksen
        # di atas dasar, cincin krem tipis di antaranya
        tex = nt.nodes.new("ShaderNodeTexVoronoi")
        tex.feature = 'DISTANCE_TO_EDGE'
        tex.inputs["Scale"].default_value = 2.4
        ramp = nt.nodes.new("ShaderNodeValToRGB")
        ramp.color_ramp.elements[0].position = 0.10
        ramp.color_ramp.elements[0].color = (*C(accent), 1)
        ramp.color_ramp.elements[1].position = 0.30
        ramp.color_ramp.elements[1].color = (*C(base), 1)
        mid = ramp.color_ramp.elements.new(0.19)
        mid.color = (*C((0.97,0.92,0.78)), 1)
        nt.links.new(mp.outputs[0], tex.inputs[0])
        nt.links.new(tex.outputs["Distance"], ramp.inputs[0])
        nt.links.new(ramp.outputs[0], bsdf.inputs["Base Color"])
    else:  # kotak plaid dua warna kontras
        tex = nt.nodes.new("ShaderNodeTexChecker")
        tex.inputs["Color1"].default_value = (*C(base), 1)
        tex.inputs["Color2"].default_value = (*C(accent), 1)
        tex.inputs["Scale"].default_value = 2.0
        nt.links.new(mp.outputs[0], tex.inputs[0])
        nt.links.new(tex.outputs["Color"], bsdf.inputs["Base Color"])
    return m

def mat_outline():
    m = bpy.data.materials.get("AM_GarisTepiTipis") or bpy.data.materials.new("AM_GarisTepiTipis")
    m.use_nodes=True; nt=m.node_tree; nt.nodes.clear()
    out=nt.nodes.new("ShaderNodeOutputMaterial")
    # garis tepi: hitam hanya di tepi siluet (Fresnel/LayerWeight), tengah transparan
    lw=nt.nodes.new("ShaderNodeLayerWeight"); lw.inputs[0].default_value=0.35
    ramp=nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].position=0.30; ramp.color_ramp.elements[0].color=(0,0,0,1)
    ramp.color_ramp.elements[1].position=0.55; ramp.color_ramp.elements[1].color=(1,1,1,1)
    transp=nt.nodes.new("ShaderNodeBsdfTransparent")
    black=nt.nodes.new("ShaderNodeEmission"); black.inputs[0].default_value=(0.01,0.01,0.01,1)
    black.inputs[1].default_value=1.0
    mix=nt.nodes.new("ShaderNodeMixShader")
    nt.links.new(lw.outputs["Facing"], ramp.inputs[0])
    nt.links.new(ramp.outputs[0], mix.inputs[0])
    nt.links.new(transp.outputs[0], mix.inputs[1]); nt.links.new(black.outputs[0], mix.inputs[2])
    nt.links.new(mix.outputs[0], out.inputs[0])
    return m

# Palet referensi (disampel visual dari frame)
P = {
 "dinding":  mat_noise("AM_DindingKrem",(0.96,0.92,0.84),(0.90,0.84,0.72),1.5),
 "genteng":  mat_brick("AM_GentengTerakota",(0.44,0.15,0.06),(0.76,0.36,0.16),(0.26,0.10,0.05),2.6,0.34,0.14),
 "bata":     mat_brick("AM_BataMerah",(0.55,0.22,0.15),(0.70,0.33,0.23),(0.78,0.70,0.58),3.0,0.40,0.14),
 "tanah":    mat_soil(),
 "setapak":  mat_path(),
 "pematang": mat_bund(),
 "jalan":    mat_asphalt(),
 "garis":    mat_garis(),
 "marka":    mat_marka(),
 "beton":    mat_noise("AM_BetonKrem",(0.88,0.82,0.70),(0.78,0.71,0.58),2.0),
 "kayu":     mat_noise("AM_KayuCokelat",(0.42,0.27,0.16),(0.33,0.20,0.12),3.0),
 "kayu_gelap":mat("AM_KayuGelap",(0.25,0.16,0.10)),
 "rumput":   mat_grass(),
 "daun":     mat_noise("AM_DaunHijau",(0.15,0.33,0.14),(0.22,0.42,0.18),4.0),
 "daun_muda":mat_noise("AM_DaunMuda",(0.24,0.44,0.18),(0.32,0.52,0.22),4.0),
 "daun_gelap":mat_noise("AM_DaunGelap",(0.09,0.24,0.09),(0.14,0.32,0.12),4.0),
 "batang":   mat_noise("AM_Batang",(0.35,0.24,0.15),(0.31,0.21,0.14),1.6),
 "gunung":   mat_noise("AM_Gunung",(0.30,0.42,0.30),(0.38,0.50,0.36),0.4),
 "air":      mat("AM_AirHijauKeruh",(0.35,0.62,0.52),0.25),
 "kaca":     mat("AM_KacaGelap",(0.10,0.13,0.16),0.2),
 "putih":    mat("AM_Putih",(0.96,0.95,0.92)),
 "merah":    mat("AM_Merah",(0.78,0.16,0.12)),
 "kuning":   mat("AM_Kuning",(0.95,0.75,0.20)),
 "hijau_kubah":mat("AM_KubahHijau",(0.10,0.55,0.35),0.6),
 "bambu":    mat_noise("AM_Bambu",(0.62,0.66,0.34),(0.50,0.55,0.26),3.0),
 "batu":     mat_noise("AM_BatuAbu",(0.55,0.53,0.48),(0.42,0.40,0.36),2.0),
 "padi":     mat("AM_PadiHijau",(0.30,0.56,0.22)),
 "gabah":    mat("AM_GabahEmas",(0.85,0.68,0.30)),
 "lumpur":   mat_noise("AM_LumpurSawah",(0.42,0.32,0.22),(0.34,0.25,0.17),1.5),
}

RULES = [  # (regex nama material lama, kunci palet)
 # TANAH+RUMPUT: tidak ada aturan — material/geometri ASLI desa dipertahankan
 # (koreksi pengguna 18 Des "Rumput dan tanah kembalikan ke bentuk asli")
 (r"genteng|atap_seng|seng", "genteng"),
 (r"dinding_bata|bata_merah|^bata", "bata"),
 (r"dinding|plester|dinding_krem", "dinding"),
 (r"aspal", "jalan"),
 (r"beton|teras", "beton"),
 (r"kayu|wood", "kayu"),
 (r"fir_sapling_branches", "daun"),
 (r"kulit|akar|trunk|branches|twigs|batang_pohon|island_tree_02$|jacaranda_tree_trunk", "batang"),
 (r"gumpalandaun", "daun_gelap"),  # lapisan dalam kanopi beringin: hijau gelap pengisi celah
 (r"daun_pisang|daunmuda|daun_muda", "daun_muda"),
 (r"daun|leaves|fern|island_tree|jacaranda|fir_sapling", "daun"),
 (r"batang|tulangpelepah|tangkai|pangkal", "batang"),
 (r"air", "air"),
 (r"kaca", "kaca"),
 (r"bambu", "bambu"),
 (r"batu_scan|batu", "batu"),
 (r"gabah", "gabah"),
 (r"padi|batang\.", "padi"),
 (r"kubah", "hijau_kubah"),
 (r"garis_putih", "garis"),
 (r"bendera_putih", "putih"),
 (r"garis_kuning", "marka"),
 (r"kuning", "kuning"),
 (r"merah|palang", "merah"),
 (r"gunung|kabut", "gunung"),
]

def restyle_materials():
    changed = 0
    for o in bpy.data.objects:
        if o.type != 'MESH': continue
        for slot in o.material_slots:
            if not slot.material: continue
            n = slot.material.name.lower()
            if n.startswith("am_"): continue  # sudah direstyle (mesh bersama); "batang" mengandung "bata"
            for pat, key in RULES:
                if re.search(pat, n):
                    slot.material = P[key]; changed += 1; break
    print("RESTYLE slot material diganti:", changed)

# ---------- karakter gaya referensi ----------
# Mesh primitif dibuat lewat data API (bpy.ops di scene 6,5 rb objek sangat lambat)
_MESH_CACHE = {}
def _unit_mesh(kind):
    if kind in _MESH_CACHE: return _MESH_CACHE[kind]
    import bmesh
    bm = bmesh.new()
    if kind == "sphere":
        bmesh.ops.create_uvsphere(bm, u_segments=32, v_segments=20, radius=1.0)
    elif kind == "cyl":
        bmesh.ops.create_cone(bm, cap_ends=True, segments=20, radius1=1.0, radius2=1.0, depth=1.0)
    elif kind == "cone":
        bmesh.ops.create_cone(bm, cap_ends=True, segments=28, radius1=1.0, radius2=0.0, depth=1.0)
    else:
        bmesh.ops.create_cube(bm, size=1.0)
    me = bpy.data.meshes.new("AM_unit_"+kind); bm.to_mesh(me); bm.free()
    for p in me.polygons: p.use_smooth = kind != "box"
    _MESH_CACHE[kind] = me
    return me

def add_mesh(name, kind, parent, loc=(0,0,0), scale=(1,1,1), rot=(0,0,0), material=None):
    me = _unit_mesh(kind).copy()
    o = bpy.data.objects.new(name, me); bpy.context.collection.objects.link(o)
    o.location = loc; o.scale = scale; o.rotation_euler = rot
    if material: me.materials.append(material)
    if parent: o.parent = parent
    return o

def sphere(name, parent, loc, scale, material, seg=32):
    return add_mesh(name, "sphere", parent, loc, scale, material=material)

def cyl(name, parent, loc, radius, depth, material, rot=(0,0,0), scale=(1,1,1)):
    return add_mesh(name, "cyl", parent, loc,
                    (radius*scale[0], radius*scale[1], depth*scale[2]), rot, material)

def box(name, parent, loc, scale, material, rot=(0,0,0)):
    return add_mesh(name, "box", parent, loc, scale, rot, material)

def cone(name, parent, loc, r1, r2, depth, material, rot=(0,0,0), scale=(1,1,1)):
    # cone satuan radius2=0; untuk r2>0 pakai silinder menyempit via skala tak seragam tidak bisa,
    # jadi buat mesh khusus bila perlu
    if r2 > 0.001:
        import bmesh
        bm = bmesh.new()
        bmesh.ops.create_cone(bm, cap_ends=True, segments=28, radius1=r1, radius2=r2, depth=depth)
        me = bpy.data.meshes.new(name+"_mesh"); bm.to_mesh(me); bm.free()
        for p in me.polygons: p.use_smooth = True
        o = bpy.data.objects.new(name, me); bpy.context.collection.objects.link(o)
        o.location = loc; o.scale = scale; o.rotation_euler = rot
        if material: me.materials.append(material)
        if parent: o.parent = parent
        return o
    return add_mesh(name, "cone", parent, loc, (r1*scale[0], r1*scale[1], depth*scale[2]), rot, material)

def empty(name, parent, loc=(0,0,0)):
    o = bpy.data.objects.new(name, None); bpy.context.collection.objects.link(o)
    o.location = loc
    if parent: o.parent = parent
    o.empty_display_size = 0.08
    return o

BLACK = mat("AM_Hitam",(0.02,0.02,0.02),0.6)
# Standar wajah glowing + outline tipis (pengguna 22 Des 2026 21:19 WIB,
# dari revisi Pak Mahmud 21:07): emission 0,60 putih hangat, roughness
# 0,32, subsurface 0,25; shell outline separuh kelebihan grow lama
# (kepala 1,02, torso 1,025), ramp garis (0,30;0,55).
WAJAH_GLOW_EMISSION = 0.60
WAJAH_GLOW_WARNA = (1.0, 0.98, 0.92)
OUTLINE_RAMP_TIPIS = (0.30, 0.55)
SKIN  = mat("AM_WajahGlowing",(1.0,1.0,1.0),0.32)
_bs=[n for n in SKIN.node_tree.nodes if n.type=='BSDF_PRINCIPLED'][0]
_bs.inputs["Emission Color"].default_value=(*WAJAH_GLOW_WARNA,1)
_bs.inputs["Emission Strength"].default_value=WAJAH_GLOW_EMISSION
if "Subsurface Weight" in _bs.inputs:
    _bs.inputs["Subsurface Weight"].default_value=0.25
OUTLINE = mat_outline()

def outline_of(src, parent, grow=1.0225):
    o = src.copy(); o.data = src.data.copy(); o.name = src.name+"_garis"
    bpy.context.collection.objects.link(o)
    o.parent = parent; o.location = src.location; o.rotation_euler = src.rotation_euler
    o.scale = tuple(s*grow for s in src.scale)
    o.data.materials.clear(); o.data.materials.append(OUTLINE)
    o.data.flip_normals()
    return o

def curve(name, parent, pts, bevel, material):
    cu = bpy.data.curves.new(name,'CURVE'); cu.dimensions='3D'
    cu.bevel_depth = bevel; cu.bevel_resolution = 3
    sp = cu.splines.new('BEZIER'); sp.bezier_points.add(len(pts)-1)
    for bp,p in zip(sp.bezier_points, pts):
        bp.co = p; bp.handle_left_type='AUTO'; bp.handle_right_type='AUTO'
    o = bpy.data.objects.new(name, cu); bpy.context.collection.objects.link(o)
    o.parent = parent; cu.materials.append(material)
    return o

def make_face(head, expr):
    """Wajah di sisi -Y kepala. expr: senyum/tertawa/menangis/kaget/netral"""
    g = empty("wajah_"+expr, head)
    R = 0.385  # jari-jari kepala
    def on_face(x,z,off=0.012):
        y = -math.sqrt(max(R*R-x*x-(z)**2,0.001)) - off
        return (x,y,z)
    if expr in ("senyum","netral","kaget"):
        for sx in (-1,1):
            sphere("mata", g, on_face(0.115*sx,0.02), (0.037,0.02,0.052), BLACK, 16)
            box("alis", g, on_face(0.115*sx,0.135,0.02), (0.095,0.02,0.03), BLACK,
                rot=(0,0,math.radians(-8*sx if expr!="kaget" else 14*sx)))
    if expr == "tertawa":
        # gigi diperbaiki 20 Des 11:52 WIB: gigi putih rapi jelas terbaca,
        # lidah merah muda, mulut terbuka bentuk benar, mata lengkung
        # terbalik (∩), tanpa blush pipi
        for sx in (-1,1):
            curve("mata_pejam", g, [on_face(0.055*sx,0.045,0.025), on_face(0.115*sx,0.105,0.025),
                                    on_face(0.175*sx,0.045,0.025)], 0.015, BLACK)
            box("alis", g, on_face(0.115*sx,0.175,0.02), (0.075,0.016,0.018), BLACK, rot=(0,0,math.radians(10*sx)))
        # rongga mulut terbuka bentuk D, merah gelap, rata mengikuti wajah
        # (gigi diperbaiki lagi 20 Des 12:19 WIB: gigi tidak menonjol
        # seperti balok; gigi individual kecil di dalam rongga mulut)
        # MULUT BERLUBANG (pengguna 21 Des 02:25): rongga ellipsoid
        # gelap tenggelam masuk kepala, bukan tempelan datar; bibir
        # rongga terbaca dari perpotongan dengan permukaan wajah
        _rm = sphere("mulut_tertawa", g, (0,-0.295,-0.145), (0.105,0.095,0.082),
               mat("AM_RonggaMulut",(0.30,0.05,0.07),0.9), 24)
        curve("bibir_rongga", g, [on_face(0.105*math.cos(a), -0.145+0.082*math.sin(a), 0.004)
              for a in [i*math.tau/16 for i in range(17)]], 0.008, BLACK)
        # TANPA GIGI (perintah Yang Mulia 20 Des 13:07 WIB
        # "Hapus saja lah semua giginya"): mulut tertawa terbuka
        # merah gelap + lidah saja, tidak ada gigi atas/bawah.
        # lidah merah muda kecil di dasar rongga mulut,
        # di dasar rongga, tidak menonjol
        _ld = sphere("lidah", g, (0,-0.345,-0.185), (0.058,0.045,0.034),
               mat("AM_Lidah",(0.97,0.48,0.55),0.55), 20)
    elif expr == "menangis":
        for sx in (-1,1):
            curve("mata_pejam", g, [on_face(0.06*sx,0.08,0.02), on_face(0.115*sx,0.03,0.02),
                                    on_face(0.17*sx,0.08,0.02)], 0.011, BLACK)
            box("alis", g, on_face(0.115*sx,0.15,0.02), (0.075,0.016,0.018), BLACK, rot=(0,0,math.radians(-22*sx)))
            cone("air_mata", g, (0.14*sx, on_face(0.14*sx,-0.05)[1]-0.01, -0.09), 0.028, 0.004, 0.09,
                 mat("AM_AirMata",(0.35,0.65,0.95),0.2), rot=(math.pi,0,0))
        curve("mulut_sedih", g, [on_face(-0.07,-0.17,0.02), on_face(0,-0.115,0.02),
                                 on_face(0.07,-0.17,0.02)], 0.011, BLACK)
    elif expr == "kaget":
        sphere("mulut_o", g, (0,-0.315,-0.14), (0.048,0.075,0.062),
               mat("AM_RonggaMulut",(0.30,0.05,0.07),0.9), 20)
    elif expr == "senyum":
        curve("mulut_senyum", g, [on_face(-0.085,-0.10,0.02), on_face(0,-0.165,0.02),
                                  on_face(0.085,-0.10,0.02)], 0.011, BLACK)
    else:
        curve("mulut_datar", g, [on_face(-0.06,-0.14,0.02), on_face(0.06,-0.14,0.02)], 0.011, BLACK)
    sphere("hidung", g, on_face(0,-0.03,0.02), (0.02,0.02,0.028), BLACK, 12)
    return g

# ---------- lip-sync dialog karakter (perintah Yang Mulia 20 Des
# 2026 20:02 WIB, berlaku Pak Wiryo dan seterusnya) ----------
# Bila narator mengimplementasikan narasi/dialog KARAKTER, mulut
# karakter itu ikut bergerak buka-tutup mengikuti kata/amplitudo VO
# dialognya, supaya video lebih terasa. Narasi biasa (Bodi) mulut
# semua karakter TERTUTUP (ekspresi statis). Tertawa tetap TANPA
# gigi (mulut terbuka merah gelap + lidah, mata lengkung, TANPA blush pipi (02:25))
# dan tidak ditimpa lip-sync. Produksi WAJIB: hitung envelope
# amplitudo per frame dari chunk VO dialog (envelope_dari_wav),
# tanam datanya di animasi.py, panggil set_lipsync(root, amp)
# tiap frame SETELAH set_expr/pose (amp 0 di luar dialog).
def buat_mulut_lipsync(kepala):
    """Mulut bicara dinamis di kepala (dibuat sekali, awal sembunyi).
    Rongga merah gelap tanpa gigi + lidah kecil di dasarnya; skala
    z (tinggi bukaan) digerakkan set_lipsync mengikuti amplitudo."""
    for c in kepala.children_recursive:
        if c.name.split('.')[0] == "mulut_lipsync":
            return c
    m = sphere("mulut_lipsync", kepala, (0, -0.305, -0.145),
               (0.075, 0.085, 0.012), mat("AM_RonggaMulut", (0.30, 0.05, 0.07), 0.9), 24)
    ld = sphere("lidah_lipsync", kepala, (0, -0.345, -0.168),
                (0.045, 0.040, 0.010), mat("AM_Lidah", (0.97, 0.48, 0.55), 0.55), 20)
    m.hide_render = ld.hide_render = True
    m.hide_viewport = ld.hide_viewport = True
    return m

def pastikan_lipsync(root):
    """Buat mulut lip-sync bila rig lama (blend/slim sebelum aturan
    ini) belum punya; aman dipanggil tiap frame/produksi."""
    kepala = None
    for c in root.children_recursive:
        if c.name.split('.')[0] == "kepala":
            kepala = c; break
    return buat_mulut_lipsync(kepala) if kepala else None

def set_lipsync(root, amp):
    """Gerakkan mulut mengikuti amplitudo VO dialog 0..1.

    amp <= 0,07 (jeda antar-kata / narasi biasa): mulut lip-sync
    sembunyi, mulut ekspresi statis kembali tampil. amp besar:
    bukaan makin tinggi + sedikit menyempit, lidah tampil di dasar
    rongga. Wajah tertawa/menangis tidak ditimpa. Panggil SETELAH
    set_expr tiap frame; aktor yang tidak sedang dialog amp=0."""
    amp = max(0.0, min(1.0, float(amp or 0.0)))
    mulut = pastikan_lipsync(root)
    if mulut is None:
        return 0.0
    lidah = None
    wajah_aktif = None
    statis = []
    for c in root.children_recursive:
        nm = c.name.split('.')[0]
        if nm == "lidah_lipsync":
            lidah = c
        elif nm.startswith("wajah_") and not c.hide_render:
            wajah_aktif = nm[6:]
        elif nm.startswith("mulut_") and nm != "mulut_lipsync":
            statis.append(c)
    if wajah_aktif in ("tertawa", "menangis"):
        amp = 0.0
    aktif = amp > 0.07
    mulut.hide_render = mulut.hide_viewport = not aktif
    if aktif:
        mulut.scale = (0.078 - 0.018 * amp, 0.085, 0.012 + 0.058 * amp)
        mulut.location = (0, -0.305, -0.145 - 0.010 * amp)
    if lidah is not None:
        lidah.hide_render = lidah.hide_viewport = not (aktif and amp > 0.35)
        if aktif:
            lidah.scale = (0.040 + 0.012 * amp, 0.040, 0.008 + 0.014 * amp)
            lidah.location = (0, -0.345, -0.168 - 0.018 * amp)
    for c in statis:
        # mulut statis hanya tampil bila wajahnya aktif dan tidak
        # sedang bicara; wajah lain tetap sembunyi seperti set_expr
        grup = c.parent.name.split('.')[0] if c.parent else ""
        tampil_statis = (not aktif) and grup == "wajah_" + str(wajah_aktif)
        c.hide_render = c.hide_viewport = not tampil_statis
    return amp if aktif else 0.0

def envelope_dari_wav(path, fps=24):
    """Envelope amplitudo VO per frame untuk lip-sync dialog.

    RMS per 1/fps detik, dinormalisasi persentil 95, dihaluskan
    3 frame, gerbang jeda <0,10 = 0 (mulut menutup antar-kata).
    Hasil list float 0..1; tanam sebagai digit 0-9 di animasi.py
    produksi (chunk VO tidak ikut ke repo render publik)."""
    import struct, wave
    w = wave.open(path)
    ch, sw, sr = w.getnchannels(), w.getsampwidth(), w.getframerate()
    raw = w.readframes(w.getnframes()); w.close()
    fmt = {1: 'b', 2: 'h', 4: 'i'}[sw]
    vals = struct.unpack('<' + fmt * (len(raw) // sw), raw)
    mono = [sum(vals[i:i + ch]) / ch for i in range(0, len(vals), ch)]
    maks = float(2 ** (8 * sw - 1)); per = max(1, int(sr / fps)); rms = []
    for i in range(0, len(mono), per):
        seg = mono[i:i + per]
        rms.append(math.sqrt(sum(x * x for x in seg) / max(1, len(seg))) / maks)
    urut = sorted(rms)
    p95 = urut[int(0.95 * (len(urut) - 1))] if urut else 1.0
    env = [min(1.0, r / (p95 or 1.0)) for r in rms]
    hasil = []
    for i in range(len(env)):
        v = sum(env[max(0, i - 1):i + 2]) / len(env[max(0, i - 1):i + 2])
        hasil.append(0.0 if v < 0.10 else (v - 0.10) / 0.90)
    return hasil

# ---------- hijab rapi Claude (perintah Yang Mulia 26 Des 2026
# 21:26 WIB "Gas gabung permanen hijab rapi ini ke desa",
# sesudah still 4 pose Bu Mira disetujui) ----------
# Geometri satu kain utuh dari bu_mira_hijab_claude.py buatan
# Claude (hijab-claude/, chat ad76fd92): puncak kepala -> bukaan
# wajah oval -> drape dada berlipat jatuh, lipatan dalam tepi
# wajah menempel kepala. Karakter Claude lebih kecil (kepala
# r 0,235 pusat z 0,82, tinggi 1,12) daripada warga desa
# (kepala r 0,385 pusat z 1,26), jadi grid dipetakan: xy skala
# 1,48 di cangkang menirus melebar 1,62 di ujung drape, z lewat
# jangkar _peta_z_hijab (puncak 1,70, bukaan wajah bawah 0,96,
# ujung drape depan 0,60/samping 0,68; drape lebih lebar +
# kunci samping/diagonal nyaris tidak menarik masuk supaya
# tidak menembus torso — audit 26 Des 673 tembusan). Solver bake per-frame
# Claude TIDAK dipakai (tidak ikut render GitHub); kain dipecah
# dua seperti hijab sebelumnya — cangkang `jilbab` di kepala
# (baris 0-47 + lipatan tepi wajah), juntaian `jilbab_dada` di
# badan (baris 42-akhir) — dengan shape key + driver
# pasang_driver_jilbab nama sama, sehingga pose produksi lama
# tetap anti-tembus dan hasil tersimpan di blend. Tanpa celah
# lengan: lengan keluar dari BAWAH drape, pose ekstrem drape
# terdorong lengan lewat shape key/driver.
# LUBANG LEHER SAMPING (koreksi Yang Mulia 26 Des 22:35 WIB):
# kunci samping cangkang mengangkat tepi bawahnya (+0,16 z,
# driver 0,505 pada pose berdiri lengan 13 derajat) sedangkan
# kunci samping juntaian menarik masuk ke bawah, sehingga
# tepi cangkang z 0,991 terpisah dari tepi juntaian z 0,965 di
# sisi leher dan kepala putih terlihat. Perbaikan: mesh
# jembatan `jilbab_leher` di badan (baris grid 38-53, skala
# atas 1,015 di luar cangkang, bawah 0,965 masuk juntaian)
# menutup sambungan leher; kunci samping/diagonalnya hanya
# aktif lewat driver ambang saat lengan benar-benar terangkat
# (ry > 0,85 rad) supaya tidak masuk jalur lengan — juntaian
# yang ikut terangkat terbukti menembus lengan atas 184
# pasangan audit, dan cangkang diperpanjang menembus torso.
_HIJAB_NC = 97

def _peta_z_hijab(z):
    jangkar = ((0.30, 0.58), (0.39, 0.68), (0.52, 0.90),
               (0.592, 0.96), (0.70, 1.10), (0.82, 1.26),
               (0.95, 1.50), (1.045, 1.70))
    if z <= jangkar[0][0]:
        return jangkar[0][1]
    for (z0, d0), (z1, d1) in zip(jangkar, jangkar[1:]):
        if z <= z1:
            return d0 + (d1-d0)*(z-z0)/(z1-z0)
    return jangkar[-1][1]

def _grid_hijab_rapi():
    """Grid [baris][kolom] hijab rapi Claude di ruang root desa.
    Kolom 0/96 = tepi bukaan wajah (baris wajah) atau sambungan
    tengah depan (baris tertutup). Kembalikan (grid, baris_buka,
    lipatan) — lipatan = titik lipatan dalam tepi wajah
    [(baris, titik_kiri, titik_kanan), ...]."""
    NC = _HIJAB_NC
    zt, zb, amax = 1.045, 0.592, 0.86
    zc, h = (zt + zb) / 2, (zt - zb) / 2
    cz, rz = 0.825, 0.29
    baris = []
    for i in range(9):                      # ubun-ubun
        t = i / 9
        a = t * math.acos((zt - cz) / rz)
        baris.append((cz + rz * math.cos(a), 0.0, 0.0))
    for i in range(36):                     # sekeliling wajah
        t = math.pi * i / 35
        baris.append((zc + h * math.cos(t), amax * math.sin(t)**0.85, 0.0))
    for i in range(1, 6):                   # leher
        baris.append((zb + (0.52 - zb) * i / 6, 0.0, 0.0))
    for i in range(16):                     # drape
        baris.append((0.52, 0.0, i / 15))
    pz = [.33, .40, .46, .52, .57, .63, .70]
    px = [.248, .228, .208, .188, .178, .207, .249]
    py = [.208, .193, .178, .168, .173, .202, .243]
    def interp(z, ys):
        if z <= pz[0]:
            return ys[0]
        for k in range(len(pz) - 1):
            if z <= pz[k+1]:
                return ys[k] + (ys[k+1]-ys[k])*(z-pz[k])/(pz[k+1]-pz[k])
        return ys[-1]
    def radial(th, rx, ry):
        return 1 / math.sqrt((math.sin(th)/rx)**2 + (math.cos(th)/ry)**2)
    grid = []
    for z0, al, s in baris:
        row = []
        for j in range(NC):
            th = al + (2*math.pi - 2*al) * j / (NC - 1)   # th=0 depan
            c = math.cos(th)
            z = z0
            if z0 <= 0.52:
                hem = 0.39 - 0.07*max(c, 0)**4 - 0.04*max(-c, 0)**2
                z = 0.52 - s * (0.52 - hem)
            if z >= 0.70:
                k = math.sqrt(max(1 - ((z-cz)/rz)**2, 0))
                r = radial(th, .278, .272) * k
            else:
                r = radial(th, interp(z, px), interp(z, py))
            r *= 1 + 0.045 * s**1.5 * (0.5 + 0.5*math.sin(9*th + 0.7))
            skala = 1.62 + (1.48 - 1.62) * min(1.0, max(0.0, (z-0.39)/0.31))
            row.append((r*math.sin(th)*skala, -r*c*skala,
                        _peta_z_hijab(z)))
        grid.append(row)
    buka = [i for i, b in enumerate(baris) if b[1] > 1e-6]
    buka = list(range(buka[0]-1, buka[-1]+2))
    # lipatan dalam tepi wajah: titik tepi ditarik menempel
    # ellipsoid kepala desa (pusat z 1,26, r 0,40/0,40/0,41)
    lipatan = []
    for i in buka:
        pasangan = []
        for kolom in (0, NC-1):
            x, y, z = grid[i][kolom]
            d = (x, y, z - 1.26)
            n = math.sqrt((d[0]/0.40)**2 + (d[1]/0.40)**2
                          + (d[2]/0.41)**2)
            f = 1.0 / max(n, 1.0)
            pasangan.append((d[0]*f, d[1]*f, 1.26 + d[2]*f))
        lipatan.append((i, pasangan[0], pasangan[1]))
    return grid, buka, lipatan

def _mesh_hijab(nama, grid, i0, i1, geser_z, material, parent,
                tuck=1.0, lipatan=None, skala_atas=1.0,
                skala_bawah=1.0):
    """Mesh baris grid i0..i1 (kolom 0..96, tanpa wrap — tepi
    bukaan wajah terbuka). lipatan: titik lipatan dalam tepi
    wajah yang disambung ke kolom 0/96 baris buka. skala_atas/
    bawah: skala xy baris pertama/terakhir (jembatan leher:
    atas di luar cangkang, bawah masuk juntaian)."""
    NC = _HIJAB_NC
    verts = []
    baris_vertex = []
    for i in range(i0, i1+1):
        f = tuck + (1.0-tuck)*min(1.0, (i-i0)/4.0) if tuck < 1.0 else 1.0
        f *= skala_atas + (skala_bawah-skala_atas) * \
            (i-i0)/max(1.0, float(i1-i0))
        for p in grid[i]:
            verts.append((p[0]*f, p[1]*f, p[2]-geser_z))
            baris_vertex.append(i)
    faces = []
    for i in range(i1-i0):
        for j in range(NC-1):
            a, b = i*NC+j, i*NC+j+1
            faces.append((a, b, b+NC, a+NC))
    if lipatan:
        for sisi, kolom in ((1, 0), (2, NC-1)):
            awal = len(verts)
            for i, kiri, kanan in lipatan:
                p = kiri if sisi == 1 else kanan
                verts.append((p[0], p[1], p[2]-geser_z))
                baris_vertex.append(i)
            for k in range(len(lipatan)-1):
                i = lipatan[k][0]
                a = (i-i0)*NC + kolom
                b = (lipatan[k+1][0]-i0)*NC + kolom
                q = (a, awal+k, awal+k+1, b)
                faces.append(q if sisi == 1 else q[::-1])
    me = bpy.data.meshes.new(nama+"_mesh")
    me.from_pydata(verts, [], faces); me.update()
    # arah normal keluar: uji poligon paling belakang
    if me.polygons:
        p = max(me.polygons, key=lambda f: f.center.y)
        if p.normal.y < 0:
            me.flip_normals()
    for pol in me.polygons:
        pol.use_smooth = True
    if material:
        me.materials.append(material)
    o = bpy.data.objects.new(nama, me)
    bpy.context.collection.objects.link(o)
    o.parent = parent
    sol = o.modifiers.new("Tebal", "SOLIDIFY")
    sol.thickness = 0.004; sol.offset = 0.0
    o["baris_vertex_hijab"] = baris_vertex
    return o

def _kunci_hijab(obj, i0, i1, cangkang=False, leher=False):
    """Shape key lemas hijab rapi: nama sama dengan hijab
    sebelumnya supaya driver pasang_driver_jilbab berlaku apa
    adanya. Bobot membesar ke ujung bawah, sektor arah xy."""
    NC = _HIJAB_NC
    baris_vertex = list(obj.get("baris_vertex_hijab", []))
    obj.shape_key_add(name="Basis")
    def kunci(nama_k, arah, geser, pangkal=0.0, pangkat=12,
              profil_tengah=False, profil_atas=False):
        sk = obj.shape_key_add(name=nama_k, from_mix=False)
        sk.slider_min, sk.slider_max = -1.0, 1.0
        # foreach_set sekali: penugasan v.co satu-satu memicu
        # evaluasi depsgraph seluruh dunia besar per vertex
        # (terbukti >2 mnt per cangkang di blend desa 26 Des)
        hasil = []
        for idx, v in enumerate(sk.data):
            i = baris_vertex[idx] if idx < len(baris_vertex) else i0 + idx//NC
            x, y, z = v.co
            if cangkang:
                dalam = min(1.0, max(0.0, (0.30-z)/0.65)**1.2)
                if z < -0.05 and abs(x) > 0.15:
                    dalam = max(dalam, 0.85)
            else:
                t_bawah = max(0.0, (i-i0)/max(1.0, float(i1-i0)))
                if profil_atas:
                    # bobot terbesar di baris atas juntaian:
                    # mengikuti angkatan cangkang supaya sambungan
                    # leher tidak berlubang (26 Des 22:35 WIB)
                    dalam = 0.85*(1.0-t_bawah)**1.2
                else:
                    dalam = pangkal + (1-pangkal)*t_bawah**1.2
                if profil_tengah:
                    dalam *= 0.25 + 0.75*math.sin(
                        math.pi*min(1.0, t_bawah))**0.7
            if arah is None:
                w = dalam
            else:
                r = math.hypot(x, y) or 1.0
                dot = (x/r)*arah[0] + (y/r)*arah[1]
                w = dalam*max(0.0, dot)**pangkat
            hasil.extend((x+geser[0]*w, y+geser[1]*w, z+geser[2]*w))
        sk.data.foreach_set("co", hasil)
    if cangkang:
        kunci("depan_kiri", (-0.45, -0.89), (-0.55, -0.10, 0.30), pangkat=2)
        kunci("depan_kanan", (0.45, -0.89), (0.55, -0.10, 0.30), pangkat=2)
        kunci("atas_kiri", (-0.80, -0.60), (-0.55, -0.10, 0.30), pangkat=2)
        kunci("atas_kanan", (0.80, -0.60), (0.55, -0.10, 0.30), pangkat=2)
        kunci("samping_kiri", (-1.0, 0.0), (-0.10, 0, 0.16))
        kunci("samping_kanan", (1.0, 0.0), (0.10, 0, 0.16))
        kunci("diagonal_kiri", (-0.89, -0.45), (-0.12, -0.02, 0.14))
        kunci("diagonal_kanan", (0.89, -0.45), (0.12, -0.02, 0.14))
        kunci("ayun_x", None, (0.04, 0, 0))
        kunci("ayun_y", None, (0, -0.10, 0.07))
    else:
        if leher:
            # depan jembatan sama juntaian (angkat panel), tapi
            # drivernya berambang rx di pasang_driver_jilbab:
            # hanya lengan benar-benar maju (menunjuk/membungkuk)
            # yang mengangkat, kaget/melambai tidak
            kunci("depan_kiri", (-0.60, -0.80), (-0.10, -0.26, 0.40),
                  pangkal=0.25, pangkat=5)
            kunci("depan_kanan", (0.60, -0.80), (0.10, -0.26, 0.40),
                  pangkal=0.25, pangkat=5)
        else:
            kunci("depan_kiri", (-0.60, -0.80), (-0.10, -0.26, 0.40),
                  pangkal=0.25, pangkat=5)
            kunci("depan_kanan", (0.60, -0.80), (0.10, -0.26, 0.40),
                  pangkal=0.25, pangkat=5)
        kunci("belakang_kiri", (-0.60, 0.80), (-0.10, 0.15, 0.38),
              pangkal=0.25, pangkat=5)
        kunci("belakang_kanan", (0.60, 0.80), (0.10, 0.15, 0.38),
              pangkal=0.25, pangkat=5)
        kunci("atas_kiri", (-0.80, -0.60), (-0.42, -0.34, 0.16),
              pangkal=0.55, pangkat=4)
        kunci("atas_kanan", (0.80, -0.60), (0.42, -0.34, 0.16),
              pangkal=0.55, pangkat=4)
        if leher:
            # jembatan leher: samping/diagonal mengembang keluar
            # menjauhi lengan terangkat (driver ambang di
            # pasang_driver_jilbab), bobot baris atas
            kunci("samping_kiri", (-1.0, 0.0), (-0.30, 0, -0.10),
                  profil_atas=True)
            kunci("samping_kanan", (1.0, 0.0), (0.30, 0, -0.10),
                  profil_atas=True)
            kunci("diagonal_kiri", (-0.89, -0.45),
                  (-0.26, -0.02, -0.08), profil_atas=True)
            kunci("diagonal_kanan", (0.89, -0.45),
                  (0.26, -0.02, -0.08), profil_atas=True)
            kunci("ayun_x", None, (0.06, 0, 0))
            kunci("ayun_y", None, (0, 0.02, -0.05),
                  profil_atas=True)
        else:
            kunci("samping_kiri", (-0.89, -0.45), (0.02, 0.0, -0.04),
                  pangkal=0.10, pangkat=4, profil_tengah=True)
            kunci("samping_kanan", (0.89, -0.45), (-0.02, 0.0, -0.04),
                  pangkal=0.10, pangkat=4, profil_tengah=True)
            kunci("diagonal_kiri", (-0.89, -0.45),
                  (0.03, -0.01, -0.03), pangkal=0.55)
            kunci("diagonal_kanan", (0.89, -0.45),
                  (-0.03, -0.01, -0.03), pangkal=0.55)
            kunci("ayun_x", None, (0.06, 0, 0))
            kunci("ayun_y", None, (0, 0.05, 0))

def _garis_tepi_hijab(src, parent, pusat=(0, 0, 0)):
    """Outline hitam tipis hijab: salinan mesh digeser keluar
    sepanjang normal 0,005, normal dibalik, material OUTLINE
    standar; shape key ikut tersalin, driver dipasang
    pasang_driver_jilbab."""
    o = src.copy(); o.data = src.data.copy()
    o.name = src.name + "_garis"
    bpy.context.collection.objects.link(o)
    o.parent = parent; o.location = src.location
    o.rotation_euler = src.rotation_euler; o.scale = src.scale
    me = o.data
    # offset radial ke DALAM dari pusat kepala/badan: salinan
    # outline tertutup kain di tengah, hanya siluetnya yang
    # menyembul hitam; offset keluar menggelapkan seluruh kain
    # (terbukti hijab krem jadi abu cokelat)
    def geser(verts):
        hasil = []
        for v in verts:
            n = tuple(v.co[k] - pusat[k] for k in range(3))
            l = math.sqrt(sum(x*x for x in n)) or 1.0
            hasil.extend(v.co[k] - 0.004*n[k]/l for k in range(3))
        verts.foreach_set("co", hasil)
    geser(me.vertices)
    if me.shape_keys:
        for kb in me.shape_keys.key_blocks[1:]:
            geser(kb.data)
    me.materials.clear(); me.materials.append(OUTLINE)
    # normal dibalik: material OUTLINE (LayerWeight Facing)
    # transparan di tengah, hitam hanya di siluet
    me.flip_normals()
    o.visible_shadow = False
    return o

def _tabung_tepi(nama, titik, radius, material, parent):
    """Tabung tertutup mengelilingi titik-titik tepi kain
    (tepi wajah / ujung bawah hijab Claude)."""
    n = len(titik); sisi = 8
    verts = []
    for i, p in enumerate(titik):
        a = titik[(i-1) % n]; b = titik[(i+1) % n]
        t = tuple(b[k]-a[k] for k in range(3))
        l = math.sqrt(sum(x*x for x in t)) or 1.0
        t = tuple(x/l for x in t)
        ref = (0, 1, 0) if abs(t[1]) < 0.9 else (1, 0, 0)
        u = (t[1]*ref[2]-t[2]*ref[1], t[2]*ref[0]-t[0]*ref[2],
             t[0]*ref[1]-t[1]*ref[0])
        l = math.sqrt(sum(x*x for x in u)) or 1.0
        u = tuple(x/l for x in u)
        v = (t[1]*u[2]-t[2]*u[1], t[2]*u[0]-t[0]*u[2],
             t[0]*u[1]-t[1]*u[0])
        for k in range(sisi):
            an = 2*math.pi*k/sisi
            verts.append(tuple(p[m] + radius*(math.cos(an)*u[m]
                               + math.sin(an)*v[m]) for m in range(3)))
    faces = []
    for i in range(n):
        for k in range(sisi):
            a, b = i*sisi+k, i*sisi+(k+1) % sisi
            c, d = ((i+1) % n)*sisi+k, ((i+1) % n)*sisi+(k+1) % sisi
            faces.append((a, c, d, b))
    me = bpy.data.meshes.new(nama+"_mesh")
    me.from_pydata(verts, [], faces); me.update()
    for pol in me.polygons:
        pol.use_smooth = True
    if material:
        me.materials.append(material)
    o = bpy.data.objects.new(nama, me)
    bpy.context.collection.objects.link(o)
    o.parent = parent
    return o

def buat_jilbab(kepala, badan, nama, material):
    """Hijab rapi Claude permanen (26 Des 2026): cangkang
    `jilbab` di kepala (baris grid 0-47, bukaan wajah oval +
    lipatan dalam) + jembatan `jilbab_leher` di badan (baris
    38-53, menutup sambungan leher samping, koreksi lubang
    leher 26 Des 22:35 WIB) + juntaian `jilbab_dada` di badan (baris
    42-akhir, drape menutup dada/punggung berlipat jatuh),
    outline tipis standar, tabung tepi wajah + ujung bawah
    sewarna kain. Satu material semua sisi + emisi kecil
    sewarna. Shape key/driver anti-tembus nama sama dengan
    hijab sebelumnya; audit BVH audit_jilbab_anti_tembus."""
    if material and material.node_tree:
        bs = [n for n in material.node_tree.nodes
              if n.type == 'BSDF_PRINCIPLED']
        if bs:
            warna = tuple(bs[0].inputs["Base Color"].default_value)
            bs[0].inputs["Emission Color"].default_value = warna
            bs[0].inputs["Emission Strength"].default_value = 0.12
            bs[0].inputs["Roughness"].default_value = 0.92
    grid, buka, lipatan = _grid_hijab_rapi()
    akhir = len(grid)-1
    cangkang = _mesh_hijab("jilbab", grid, 0, 47, 1.26, material,
                           kepala, lipatan=lipatan)
    _kunci_hijab(cangkang, 0, 47, cangkang=True)
    _garis_tepi_hijab(cangkang, kepala)
    # tabung tepi wajah: kolom 0 turun, kolom 96 naik
    tepi = [(grid[i][0][0], grid[i][0][1], grid[i][0][2]-1.26)
            for i in buka]
    tepi += [(grid[i][_HIJAB_NC-1][0], grid[i][_HIJAB_NC-1][1],
              grid[i][_HIJAB_NC-1][2]-1.26) for i in reversed(buka)]
    tabung_tepi = _tabung_tepi("jilbab_tepi_wajah", tepi, 0.0068,
                               material, kepala)
    tabung_tepi.shape_key_add(name="Basis")
    for nama_k, arah, geser_k in (
            ("depan_kiri", (-0.45, -0.89), (-0.50, -0.10, 0.28)),
            ("depan_kanan", (0.45, -0.89), (0.50, -0.10, 0.28)),
            ("atas_kiri", (-0.80, -0.60), (-0.50, -0.10, 0.28)),
            ("atas_kanan", (0.80, -0.60), (0.50, -0.10, 0.28)),
            ("ayun_y", None, (0, -0.10, 0.07))):
        sk = tabung_tepi.shape_key_add(name=nama_k, from_mix=False)
        sk.slider_min, sk.slider_max = -1.0, 1.0
        hasil = []
        for v in sk.data:
            x, y, z = v.co
            dalam = min(1.0, max(0.0, (0.30-z)/0.65)**1.2)
            if z < -0.05 and abs(x) > 0.15:
                dalam = max(dalam, 0.85)
            if arah is None:
                w = dalam
            else:
                r = math.hypot(x, y) or 1.0
                w = dalam*max(0.0, (x/r)*arah[0]
                              + (y/r)*arah[1])**2
            hasil.extend((x+geser_k[0]*w, y+geser_k[1]*w,
                          z+geser_k[2]*w))
        sk.data.foreach_set("co", hasil)
    induk = badan if badan is not None else kepala
    geser = 0.55 if badan is not None else 1.26
    dada = _mesh_hijab("jilbab_dada", grid, 42, akhir, geser,
                       material, induk, tuck=0.96)
    _kunci_hijab(dada, 42, akhir)
    _garis_tepi_hijab(dada, induk, pusat=(0, 0, 0.16))
    # jembatan leher: menutup celah cangkang-juntaian di sisi
    # leher (lubang koreksi Yang Mulia 26 Des 22:35 WIB)
    leher = _mesh_hijab("jilbab_leher", grid, 38, 53, geser,
                        material, induk, skala_atas=1.015,
                        skala_bawah=0.965)
    _kunci_hijab(leher, 38, 53, leher=True)
    _garis_tepi_hijab(leher, induk, pusat=(0, 0, 0.16))
    ujung = [(p[0], p[1], p[2]-geser) for p in grid[akhir][:-1]]
    tabung_ujung = _tabung_tepi("jilbab_ujung", ujung, 0.0066,
                                material, induk)
    tabung_ujung.shape_key_add(name="Basis")
    for nama_k, arah, geser_k, pangkal, pangkat in (
            ("depan_kiri", (-0.60, -0.80), (-0.10, -0.26, 0.40), 0.25, 5),
            ("depan_kanan", (0.60, -0.80), (0.10, -0.26, 0.40), 0.25, 5),
            ("belakang_kiri", (-0.60, 0.80), (-0.10, 0.15, 0.38), 0.25, 5),
            ("belakang_kanan", (0.60, 0.80), (0.10, 0.15, 0.38), 0.25, 5),
            ("atas_kiri", (-0.80, -0.60), (-0.42, -0.34, 0.16), 0.55, 4),
            ("atas_kanan", (0.80, -0.60), (0.42, -0.34, 0.16), 0.55, 4),
            ("samping_kiri", (-0.89, -0.45), (0.03, -0.005, -0.035), 0.10, 4),
            ("samping_kanan", (0.89, -0.45), (-0.03, -0.005, -0.035), 0.10, 4),
            ("diagonal_kiri", (-0.89, -0.45), (0.03, -0.01, -0.03), 0.55, 12),
            ("diagonal_kanan", (0.89, -0.45), (-0.03, -0.01, -0.03), 0.55, 12),
            ("ayun_x", None, (0.06, 0, 0), 0.0, 12),
            ("ayun_y", None, (0, 0.05, 0), 0.0, 12)):
        sk = tabung_ujung.shape_key_add(name=nama_k, from_mix=False)
        sk.slider_min, sk.slider_max = -1.0, 1.0
        dalam = pangkal + (1-pangkal)*1.0
        hasil = []
        for v in sk.data:
            x, y, z = v.co
            if arah is None:
                w = dalam
            else:
                r = math.hypot(x, y) or 1.0
                w = dalam*max(0.0, (x/r)*arah[0]
                              + (y/r)*arah[1])**pangkat
            hasil.extend((x+geser_k[0]*w, y+geser_k[1]*w,
                          z+geser_k[2]*w))
        sk.data.foreach_set("co", hasil)
    return dada

def pasang_driver_jilbab(root):
    """Driver shape key jilbab dari rotasi lengan/badan/kepala:
    hem menekuk halus mengikuti gerak tiap frame, tanpa perlu
    dipanggil skrip animasi. Dipanggil make_character sesudah
    lengan dibuat, dan perbaiki_jilbab_anti_tembus.py untuk
    penduduk lama di blend."""
    d = _parts(root)
    # hijab rapi Claude: cangkang + juntaian + outline + ujung
    # bawah semuanya ber-shape key nama sama, driver sama
    bagian = [c for c in root.children_recursive
              if c.name.split('.')[0] in ("jilbab", "jilbab_dada",
                                          "jilbab_garis",
                                          "jilbab_dada_garis",
                                          "jilbab_leher",
                                          "jilbab_leher_garis",
                                          "jilbab_ujung",
                                          "jilbab_tepi_wajah")
              and c.type == 'MESH' and c.data.shape_keys]
    dada = next((c for c in bagian
                 if c.name.split('.')[0] == "jilbab_dada"), None)
    if dada is None:
        return None
    def driver(nama_k, ekspresi, variabel, subset=None):
        for obj in (subset if subset is not None else bagian):
            if obj is None or not obj.data.shape_keys:
                continue
            kb = obj.data.shape_keys.key_blocks
            if nama_k not in kb:
                continue
            kb[nama_k].driver_remove("value")
            fc = kb[nama_k].driver_add("value")
            fc.driver.type = 'SCRIPTED'
            fc.driver.expression = ekspresi
            for var, (obj, jalur) in variabel.items():
                v = fc.driver.variables.new(); v.name = var
                v.type = 'SINGLE_PROP'
                v.targets[0].id = obj
                v.targets[0].data_path = jalur
    for side, tanda in (("kiri", 1), ("kanan", -1)):
        arm = d.get("lengan_" + side)
        if arm is None:
            continue
        # lengan maju = rotasi x negatif; hem depan terangkat
        # vertikal penuh sejak lengan maju ~40 derajat dan
        # TIDAK mereda saat lengan sangat ke atas (perbaikan
        # tembus Ep5 23 Des: pudar lama sesudah -92 derajat
        # menurunkan panel kembali ke jalur lengan capit/
        # kayu/kaget -92..-96 derajat; kunci atas menambah
        # angkatan, bukan menggantikan)
        # juntaian: panel mereda turun saat lengan sangat ke
        # atas (tangan ke mata) supaya tidak terangkat masuk
        # lengan bawah; cangkang tetap penuh menjauhi torso
        driver("depan_" + side,
               "min(1,max(0,-rx/0.70))*(1-min(1,max(0,(-rx-1.60)/0.35)))",
               {"rx": (arm, "rotation_euler[0]")},
               subset=[c for c in bagian if c.name.split('.')[0]
                       in ("jilbab_dada", "jilbab_dada_garis",
                           "jilbab_ujung")])
        # jembatan leher: angkatan depan hanya lengan benar-benar
        # maju (rx < -0,75), supaya kaget/melambai tidak
        # mengangkat jembatan masuk jalur lengan atas
        driver("depan_" + side,
               "min(1,max(0,(-rx-0.75)/0.35))*(1-min(1,max(0,(-rx-1.60)/0.35)))",
               {"rx": (arm, "rotation_euler[0]")},
               subset=[c for c in bagian if c.name.split('.')[0]
                       in ("jilbab_leher", "jilbab_leher_garis")])
        driver("depan_" + side, "min(1,max(0,-rx/0.70))",
               {"rx": (arm, "rotation_euler[0]")},
               subset=[c for c in bagian if c.name.split('.')[0]
                       in ("jilbab", "jilbab_garis",
                           "jilbab_tepi_wajah")])
        driver("belakang_" + side, "min(1,max(0,rx/0.70))",
               {"rx": (arm, "rotation_euler[0]")})
        # lengan ke atas-depan (menangis tangan ke mata):
        # panel atas ikut terangkat lemas menjauhi lengan
        driver("atas_" + side, "min(1,max(0,(-rx-1.60)/0.35))",
               {"rx": (arm, "rotation_euler[0]")})
        # lengan diagonal samping-depan (melambai): panel atas
        # melipat ke dalam menjauhi lengan atas; jembatan leher
        # hanya mengembang lewat ambang lengan terangkat
        driver("diagonal_" + side,
               "min(1,max(0,(%sry-0.05)/0.35))*min(1,max(0,-rx/0.30))"
               % ("" if tanda > 0 else "-"),
               {"ry": (arm, "rotation_euler[1]"),
                "rx": (arm, "rotation_euler[0]")},
               subset=[c for c in bagian if c.name.split('.')[0]
                       not in ("jilbab_leher", "jilbab_leher_garis")])
        driver("diagonal_" + side,
               "min(1,max(0,(%sry-0.55)/0.35))*min(1,max(0,-rx/0.30))"
               % ("" if tanda > 0 else "-"),
               {"ry": (arm, "rotation_euler[1]"),
                "rx": (arm, "rotation_euler[0]")},
               subset=[c for c in bagian if c.name.split('.')[0]
                       in ("jilbab_leher", "jilbab_leher_garis")])
        # lengan ke samping/atas: kiri rotasi y positif, kanan
        # negatif; lipatan mulai sesudah pose diam (13 derajat)
        # dan penuh di 37 derajat, supaya transisi gerak pun
        # tidak menembus kain
        # lengan ke samping/atas (tertawa/kaget): kain samping
        # ditarik masuk ke dalam lengan, penuh tanpa redaman rx
        # (juntaian Claude lebih lebar dari kerucut lama);
        # jembatan leher mengembang keluar hanya sesudah ambang
        # ry 0,55 rad supaya pose diam leher tetap rapat
        driver("samping_" + side,
               "min(1,max(0,(%sry-0.05)/0.35))"
               % ("" if tanda > 0 else "-"),
               {"ry": (arm, "rotation_euler[1]")},
               subset=[c for c in bagian if c.name.split('.')[0]
                       not in ("jilbab_leher", "jilbab_leher_garis")])
        driver("samping_" + side,
               "min(1,max(0,(%sry-0.55)/0.35))"
               % ("" if tanda > 0 else "-"),
               {"ry": (arm, "rotation_euler[1]")},
               subset=[c for c in bagian if c.name.split('.')[0]
                       in ("jilbab_leher", "jilbab_leher_garis")])
    badan, kepala = d.get("badan"), d.get("kepala")
    if badan is not None and kepala is not None:
        # hem berayun lemas berlawanan condong badan + anggukan
        driver("ayun_x", "max(-1,min(1,-rz*2.2-kz*1.2))",
               {"rz": (badan, "rotation_euler[2]"),
                "kz": (kepala, "rotation_euler[2]")})
        driver("ayun_y", "max(-1,min(1,rx*1.6+kx*0.9))",
               {"rx": (badan, "rotation_euler[0]"),
                "kx": (kepala, "rotation_euler[0]")},
               subset=[c for c in bagian if c.name.split('.')[0]
                       in ("jilbab_dada", "jilbab_dada_garis",
                           "jilbab_leher", "jilbab_leher_garis",
                           "jilbab_ujung")])
        # cangkang/tepi wajah: tanda dibalik — membungkuk
        # (badan rx negatif) mengangkat tepi bawah cangkang
        # menjauhi torso, anggukan kepala tetap menjauh
        driver("ayun_y", "max(-1,min(1,-rx*1.6+kx*0.9))",
               {"rx": (badan, "rotation_euler[0]"),
                "kx": (kepala, "rotation_euler[0]")},
               subset=[c for c in bagian if c.name.split('.')[0]
                       in ("jilbab", "jilbab_garis",
                           "jilbab_tepi_wajah")])
    return dada

def headgear(head, kind, color, nama="x", badan=None):
    m = mat("AM_Topi_"+nama, color, 0.7)
    if kind == "caping":
        cone("caping", head, (0,0,0.27), 0.58, 0.10, 0.22, mat("AM_CapingAnyaman",(0.85,0.68,0.38)))
        cyl("caping_puncak", head, (0,0,0.40), 0.055, 0.07, mat("AM_CapingAnyaman",(0.85,0.68,0.38)))
    elif kind == "peci":
        cyl("peci", head, (0,0,0.30), 0.31, 0.22, BLACK, scale=(1,0.92,1))
    elif kind == "topi_cap":
        sphere("topi_cap", head, (0,0.04,0.12), (0.42,0.42,0.34), m)
        cyl("lidah_topi", head, (0,-0.46,0.18), 0.22, 0.03, m, scale=(1.15,1.3,1))
        box("logo_topi", head, (0,-0.40,0.30), (0.13,0.02,0.11), P["putih"], rot=(math.radians(-18),0,0))
        box("logo_oranye", head, (0,-0.415,0.30), (0.055,0.02,0.07), mat("AM_Oranye",(0.95,0.55,0.10)),
            rot=(math.radians(-18),0,0))
    elif kind == "topi_polos":
        # topi cap POLOS (koreksi pengguna 21 Des 2026 01:54 WIB:
        # "topi nya polos saja" — tanpa lampu senter kepala, tanpa
        # hiasan/logo/tulisan apa pun): kubah gelap + lidah topi
        # polos, jambul rambut hitam di sisi kepala (ciri referensi)
        sphere("topi_polos_kubah", head, (0,0.04,0.12), (0.42,0.42,0.34), m)
        cyl("lidah_topi", head, (0,-0.52,0.15), 0.23, 0.04, m,
            rot=(math.radians(6),0,0), scale=(1.1,1.55,1))
        for sx in (-1,1):
            sphere("jambul_samping", head, (0.37*sx,0.02,0.02),
                   (0.09,0.13,0.17), BLACK, 18)
    elif kind == "jilbab":
        buat_jilbab(head, badan, nama, m)
    elif kind == "sanggul":
        sphere("rambut", head, (0,0.05,0.13), (0.42,0.42,0.36), BLACK)
        cyl("poni", head, (0,0.01,0.20), 0.405, 0.17, BLACK, scale=(1,0.97,1))
        sphere("sanggul", head, (0,0.34,0.27), (0.13,0.13,0.13), BLACK, 20)
    elif kind == "rambut_panjang":
        sphere("rambut", head, (0,0.06,0.12), (0.42,0.42,0.37), BLACK)
        cyl("poni", head, (0,0.02,0.20), 0.405, 0.17, BLACK, scale=(1,0.97,1))
        box("rambut_belakang", head, (0,0.34,-0.30), (0.48,0.12,0.66), BLACK)
    else:  # rambut mangkok hitam menutup separuh atas kepala, poni lurus (referensi)
        sphere("rambut_mangkok", head, (0,0.04,0.13), (0.42,0.42,0.36), BLACK)
        cyl("poni", head, (0,0.0,0.20), 0.41, 0.18, BLACK, scale=(1,0.97,1))

# Aturan pakaian (perintah Yang Mulia 20 Des 2026 18:55 WIB,
# menggantikan aturan 18:46): SEMUA pria (tua dan muda) pakai
# celana panjang, WANITA pakai rok bermotif. Berlaku permanen
# semua penduduk dan produksi berikutnya; slim lama tidak boleh
# dipakai lagi.
PAKAIAN_PENDUDUK = {
    # semua pria -> celana panjang
    "darto": "pria", "haji": "pria", "kardi": "pria", "lurah": "pria",
    "mbah_karto": "pria", "pak_bambang": "pria", "pak_joyo": "pria",
    "pak_jumadi": "pria", "rahmat": "pria", "wiryo": "pria",
    "agus": "pria", "anak_bima": "pria", "anak_ngaji1": "pria",
    "budi": "pria", "joko": "pria", "slamet": "pria", "pak_salim": "pria",
    # wanita/anak perempuan -> rok bermotif
    "anak_ngaji2": "wanita", "anak_sinta": "wanita", "bu_ani": "wanita",
    "bu_mira": "wanita", "bu_rina": "wanita", "bu_wulan": "wanita",
    "lastri": "wanita", "rina": "wanita", "sari": "wanita",
    "wati": "wanita", "yati": "wanita",
}
def pakaian_untuk(name, cfg=None):
    """Kelas pakaian penduduk: 'pria'/'wanita' (18:55 WIB).

    cfg["pakaian"] menang (nilai lama 'tua'/'muda' = 'pria'); lalu
    tabel PAKAIAN_PENDUDUK; karakter baru ditebak dari penutup
    kepala/nama (jilbab/sanggul/rambut panjang/bu_ = wanita,
    sisanya pria)."""
    cfg = cfg or {}
    if cfg.get("pakaian") in ("pria", "tua", "muda"):
        return "pria"
    if cfg.get("pakaian") == "wanita":
        return "wanita"
    if name in PAKAIAN_PENDUDUK:
        return PAKAIAN_PENDUDUK[name]
    if cfg.get("kepala_tutup") in ("jilbab", "sanggul", "rambut_panjang") \
            or name.startswith(("bu_", "mbak_", "neng_")):
        return "wanita"
    return "pria"

CELANA_PALET = [
    ((0.10,0.16,0.38),(0.97,0.88,0.68)),   # navy + krem
    ((0.32,0.20,0.12),(0.98,0.80,0.38)),   # coklat + emas
    ((0.12,0.32,0.22),(0.96,0.90,0.68)),   # hijau tua + krem
    ((0.22,0.24,0.28),(0.98,0.78,0.25)),   # abu gelap + kuning
    ((0.42,0.14,0.18),(0.97,0.88,0.70)),   # marun + krem
    ((0.08,0.34,0.38),(0.98,0.82,0.28)),   # teal gelap + kuning
]
def celana_style(name, base=None, accent=None):
    b, a = CELANA_PALET[sum(name.encode()) % len(CELANA_PALET)]
    return (base or b, accent or a)

def buat_sarung(badan, name, base=None, accent=None, kind=None):
    """Sarung bermotif jelas pria tua di pinggang-kaki karakter.

    Grup `sarung_grup` di badan supaya pose duduk bisa memiringkan
    sarung menutupi paha tanpa menembus bangku. Isi: kerucut kain
    motif besar + ban pinggang + lis bawah warna aksen + lipatan
    depan (ciri sarung). Motif perintah Yang Mulia 20 Des 18:35 WIB,
    tidak dipakai penduduk sejak aturan 18:55 WIB (semua pria celana)."""
    base, accent, kind = sarung_style(name, base, accent, kind)
    grup = empty("sarung_grup", badan, (0,0,0))
    kain = cone("sarung", grup, (0,0,-0.09), 0.315, 0.235, 0.38,
                mat_sarung("AM_Sarung_"+name, base, accent, kind),
                scale=(1,0.80,1))
    # tanpa garis tepi shell: outline menelan ban pinggang/lis bawah
    # jadi pita hitam; motif + lis aksen sudah menegaskan tepi kain
    aksen = mat("AM_SarungAksen_"+name, accent, 0.9)
    cyl("sarung_pinggang", grup, (0,0,0.085), 0.242, 0.06, aksen,
        scale=(1,0.80,1))
    cyl("sarung_lis_bawah", grup, (0,0,-0.265), 0.318, 0.04, aksen,
        scale=(1,0.80,1))
    box("sarung_lipatan", grup, (0.085,-0.215,-0.09), (0.06,0.02,0.34),
        aksen, rot=(math.radians(-10),0,0))
    grup["sarung_motif"] = kind
    return grup

def buat_rok(badan, name, base=None, accent=None, kind=None):
    """Rok bermotif jelas wanita: kerucut lebih mekar dari sarung,
    motif besar kontras sama keluarga sarung, ban pinggang + lis
    bawah aksen + pita depan, TANPA lipatan sarung. Grup `rok_grup`
    dimiringkan pose_duduk seperti sarung (anti-tembus bangku)."""
    base, accent, kind = sarung_style(name, base, accent, kind)
    grup = empty("rok_grup", badan, (0,0,0))
    cone("rok", grup, (0,0,-0.10), 0.34, 0.23, 0.40,
         mat_sarung("AM_RokMotif_"+name, base, accent, kind),
         scale=(1,0.80,1))
    aksen = mat("AM_RokAksen_"+name, accent, 0.9)
    cyl("rok_pinggang", grup, (0,0,0.085), 0.242, 0.06, aksen,
        scale=(1,0.80,1))
    cyl("rok_lis_bawah", grup, (0,0,-0.285), 0.343, 0.04, aksen,
        scale=(1,0.80,1))
    # pita kecil di pinggang depan (ciri rok, beda dari lipatan sarung)
    box("rok_pita_kiri", grup, (-0.055,-0.205,0.085), (0.09,0.025,0.05),
        aksen, rot=(0,0,math.radians(28)))
    box("rok_pita_kanan", grup, (0.055,-0.205,0.085), (0.09,0.025,0.05),
        aksen, rot=(0,0,math.radians(-28)))
    grup["rok_motif"] = kind
    return grup

def buat_celana(badan, kaki, name, base=None, accent=None):
    """Celana panjang semua pria, jelas terbaca dua kaki terpisah.

    Ban pinggang + panggul di badan; tiap kaki celana kerucut
    menyempit ke bawah menempel pivot kaki (ikut jalan/duduk),
    manset bawah + garis jahitan depan warna aksen kontras.
    Kaki celana memanjang ke atas pivot supaya panggul tidak
    terpisah dari paha saat duduk/jalan. `kaki` = dict
    {"kiri": empty, "kanan": empty}."""
    base, accent = celana_style(name, base, accent)
    kain = mat("AM_Celana_"+name, base, 0.9)
    aksen = mat("AM_CelanaAksen_"+name, accent, 0.9)
    grup = empty("celana_grup", badan, (0,0,0))
    sphere("celana_panggul", grup, (0,0,-0.06), (0.245,0.175,0.14), kain)
    cyl("celana_pinggang", grup, (0,0,0.03), 0.248, 0.12, kain,
        scale=(1,0.80,1))
    cyl("celana_ikat_pinggang", grup, (0,0,0.085), 0.255, 0.035, aksen,
        scale=(1,0.80,1))
    box("celana_gesper", grup, (0,-0.20,0.085), (0.07,0.025,0.045), aksen)
    for side in ("kiri", "kanan"):
        leg = kaki[side]
        # rig 21 Des: paha di pivot kaki, betis+manset di pivot lutut
        lutut = None
        for c in leg.children:
            if c.name.split('.')[0] == "lutut_"+side:
                lutut = c
        cone("celana_paha_"+side, leg, (0,0,-0.10), 0.090, 0.100, 0.42, kain)
        bawah = lutut or leg
        dz = 0.28 if lutut else 0.0
        cone("celana_betis_"+side, bawah, (0,0,-0.20+dz), 0.078, 0.090, 0.44, kain)
        cyl("celana_manset_"+side, bawah, (0,0,-0.485+dz), 0.083, 0.055, aksen)
        box("celana_jahitan_"+side, bawah, (0,-0.086,-0.26+dz),
            (0.014,0.012,0.42), aksen)
    grup["celana_warna"] = ",".join(str(round(v,2)) for v in base)
    return grup

def _tabung_stick(name, parent, z0, z1, r0, r1, x0, x1,
                  bulat_awal=False, bulat_akhir=False):
    """Tabung stick; bulat_* = ujung setengah-bulat (kapsul)
    berpusat di ujung itu dengan jari sama persis jari tabung,
    jadi sendi menyatu mulus tanpa bola yang terlihat dan
    tanpa ujung menonjol (perbaikan siku 25 Des 2026)."""
    import bmesh
    bm = bmesh.new(); seg = 14; rings = []
    arah = 1.0 if z1 >= z0 else -1.0
    profil = [(z0, r0, x0), (z1, r1, x1)]
    if bulat_awal:      # kubah mundur dari z0, pusat kubah di z0
        profil = [(z0 - arah * r0 * math.sin(a),
                   r0 * math.cos(a), x0)
                  for a in (math.radians(75), math.radians(50),
                            math.radians(25))] + profil
    if bulat_akhir:     # kubah maju dari z1, pusat kubah di z1
        profil = profil + [(z1 + arah * r1 * math.sin(a),
                            r1 * math.cos(a), x1)
                           for a in (math.radians(25),
                                     math.radians(50),
                                     math.radians(75))]
    for z, r, cx in profil:
        rings.append([bm.verts.new(
            (cx + r * math.cos(2 * math.pi * i / seg),
             r * math.sin(2 * math.pi * i / seg), z))
            for i in range(seg)])
    for a, b in zip(rings, rings[1:]):
        for i in range(seg):
            bm.faces.new((a[i], a[(i + 1) % seg],
                          b[(i + 1) % seg], b[i]))
    for ring, (z, r, cx), zz, tanda in (
            (rings[0], profil[0],
             z0 - arah * r0 if bulat_awal else z0, -arah),
            (rings[-1], profil[-1],
             z1 + arah * r1 if bulat_akhir else z1, arah)):
        tengah = bm.verts.new((cx, 0, zz))
        for i in range(seg):
            if tanda < 0:
                bm.faces.new((tengah, ring[(i + 1) % seg], ring[i]))
            else:
                bm.faces.new((tengah, ring[i], ring[(i + 1) % seg]))
    me = bpy.data.meshes.new(name + "_mesh")
    bm.to_mesh(me); bm.free()
    for p in me.polygons:
        p.use_smooth = True
    me.materials.append(BLACK)
    tube = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(tube)
    tube.parent = parent
    return tube

def stick_sendi(name, parent, pivot, z_atas, z_bawah, r_atas, r_bawah,
                x_atas=0.0, x_bawah=0.0, zona=0.065):
    """Stick polos dua ruas TANPA bola sendi (pengguna 22 Des
    2026 04:14 WIB: "sikunya tidak ada bola kecilnya, polosan
    saja, tapi tetap bisa di gerakkan").

    Ruas atas parent pangkal (bahu/pinggul), ruas bawah parent
    pivot (siku/lutut). PERBAIKAN 25 Des 2026 (Yang Mulia:
    "siku karakter kenapa tidak menyatu"): cara lama kedua ruas
    diperpanjang 0,06 melewati pivot — di tekukan cekatan
    60-100 derajat ujungnya menonjol seperti duri dan siluet
    patah/celah di sisi luar tekukan. Sekarang kedua ruas
    BERHENTI persis di pivot dan ujungnya setengah-bulat
    (kapsul) berpusat di pivot dengan jari sama persis jari
    stick di sendi: menyatu mulus semua sudut 0-100 derajat,
    diameter sendi = diameter stick (bukan bola sendi),
    tidak ada ujung menonjol. Pusat pangkal-sendi-ujung
    segaris. (Hook satu tabung dibuang 22 Des: meledak jadi
    garis panjang saat root karakter berpindah posisi.)"""
    zp, xp = pivot.location.z, pivot.location.x
    r_sendi = r_atas + (r_bawah - r_atas) * \
        (z_atas - zp) / max(0.001, z_atas - z_bawah)
    atas = _tabung_stick(name + "_atas", parent, z_atas, zp,
                         r_atas, r_sendi, x_atas, xp,
                         bulat_akhir=True)
    bawah = _tabung_stick(name + "_bawah", pivot, 0.0,
                          z_bawah - zp, r_sendi, r_bawah,
                          0.0, x_bawah - xp, bulat_awal=True)
    return atas, bawah

def make_character(cfg):
    name, pos, rotz, skala = cfg["nama"], cfg["pos"], cfg.get("rot",0), cfg.get("skala",1.0)
    root = empty("AM_"+name, None, (pos[0],pos[1],0)); root.rotation_euler=(0,0,rotz)
    root.scale=(skala,skala,skala)
    badan = empty("badan", root, (0,0,0.55))
    shirt = mat_pattern("AM_Baju_"+name, cfg["baju"], cfg["motif_warna"], cfg.get("motif","kotak"))
    torso = sphere("torso", badan, (0,0,0.16), (0.27,0.185,0.31), shirt)
    outline_of(torso, badan, 1.025)
    if cfg.get("kepala_tutup") != "jilbab":
        # kancing di bawah panel jilbab akan menembus kain (02:49)
        for i in range(3):
            sphere("kancing", badan, (0,-0.185,0.34-i*0.14), (0.02,0.012,0.02), BLACK, 10)
    kepala = empty("kepala", badan, (0,0,0.71))
    # wajah putih bersih (koreksi pengguna 21 Des 2026 02:18 WIB,
    # Pak Salim): putih murni tanpa krem/tekstur, emisi lebih kuat
    # supaya tetap bersih di cahaya hangat desa
    kulit = SKIN
    if cfg.get("wajah_putih_bersih"):
        kulit = mat("AM_WajahPutihBersih_"+name, (1.0,1.0,1.0), 0.32)
        _b = [n for n in kulit.node_tree.nodes if n.type=='BSDF_PRINCIPLED'][0]
        _b.inputs["Emission Color"].default_value = (1,1,1,1)
        _b.inputs["Emission Strength"].default_value = WAJAH_GLOW_EMISSION
    head = sphere("kepala_bulat", kepala, (0,0,0), (0.385,0.385,0.395), kulit, 40)
    outline_of(head, kepala, 1.02)
    headgear(kepala, cfg.get("kepala_tutup","rambut"), cfg.get("topi_warna",(0.08,0.12,0.30)), name, badan=badan)
    faces = {}
    for expr in ("senyum","tertawa","menangis","kaget","netral"):
        faces[expr] = make_face(kepala, expr)
        for o in [faces[expr]]+list(faces[expr].children_recursive):
            o.hide_render = expr != "senyum"; o.hide_viewport = o.hide_render
    buat_mulut_lipsync(kepala)   # lip-sync dialog 20 Des 20:02 WIB
    limbs = {}
    for side, sx in (("kiri",-1),("kanan",1)):
        # pivot bahu di dalam permukaan torso (torso rx 0.27 di z 0.16,
        # di z 0.36 lebarnya tinggal ~0.20) + bola bahu warna baju yang
        # menelan pangkal stick, supaya lengan menyatu, tidak melayang
        # (perintah pengguna 19 Des 2026)
        arm = empty("lengan_"+side, badan, (0.20*sx,0,0.36))
        if cfg.get("kepala_tutup") == "jilbab":
            # bola bahu di dalam kerucut jilbab profil pertama
            # (r 0,246 di tinggi bahu): kecil + ke dalam supaya
            # tidak menembus kain; tertutup jilbab, tidak terlihat
            sphere("bahu", badan, (0.17*sx,0,0.36), (0.06,0.055,0.06), shirt, 20)
        else:
            sphere("bahu", badan, (0.20*sx,0,0.36), (0.085,0.08,0.085), shirt, 20)
        # rig siku polos (22 Des 2026 04:14 WIB, pengguna: "sikunya
        # tidak ada bola kecilnya, polosan saja, tapi tetap bisa di
        # gerakkan"): SATU tabung stick kontinu bahu->pergelangan
        # menekuk halus di pivot siku via Hook (stick_sendi), tanpa
        # bola sendi. Pusat bahu-siku-tangan segaris. Tekukan
        # produksi hanya dari kunci_siku(); tabung sendiri sanggup
        # menekuk jauh (terbukti still 0/45/90/135 derajat).
        siku = empty("siku_"+side, arm, (0.01*sx,0,-0.29))
        # pemakai jilbab: pangkal tabung mulai lebih rendah
        # (-0,14, di dalam kerucut/hem) supaya tidak menembus
        # kain dekat leher (audit BVH Pak Rusli 22 Des);
        # pangkal tertutup hijab, tidak terlihat
        _z_atas = -0.14 if cfg.get("kepala_tutup") == "jilbab" else 0.03
        stick_sendi("lengan_stick", arm, siku, _z_atas, -0.56,
                    0.027, 0.024, x_atas=0.0, x_bawah=0.02*sx)
        sphere("tangan", siku, (0.01*sx,0,-0.27), (0.048,0.048,0.052), BLACK, 14)
        leg = empty("kaki_"+side, root, (0.10*sx,0,0.55))
        # rig lutut polos sama: tabung kontinu pinggul->pergelangan
        # kaki menekuk di pivot lutut, tanpa bola lutut
        lutut = empty("lutut_"+side, leg, (0,0,-0.28))
        stick_sendi("kaki_stick", leg, lutut, 0.02, -0.545,
                    0.028, 0.025)
        sphere("telapak", lutut, (0,-0.05,-0.265), (0.05,0.10,0.028), BLACK, 14)
        limbs[side]=(arm,leg)
    pasang_driver_jilbab(root)   # hem jilbab lemas mengikuti gerak
    # aturan pakaian 20 Des 18:55 WIB: semua pria=celana panjang,
    # wanita=rok motif. cfg lama "rok" =
    # warna dasar kain dipertahankan. cfg "sarung"/"celana" boleh
    # tuple warna dasar atau dict(base/accent/kind).
    kelas = pakaian_untuk(name, cfg)
    root["pakaian"] = kelas
    if not cfg.get("tanpa_pakaian"):
        _s = cfg.get("sarung") or cfg.get("celana") or {}
        if isinstance(_s, (tuple, list)):
            _s = {"base": tuple(_s)}
        if kelas == "wanita":
            buat_rok(badan, name,
                     base=_s.get("base") or cfg.get("rok"),
                     accent=_s.get("accent"), kind=_s.get("kind"))
        else:
            buat_celana(badan,
                        {"kiri": limbs["kiri"][1],
                         "kanan": limbs["kanan"][1]},
                        name, base=_s.get("base"),
                        accent=_s.get("accent"))
    root["am_faces"] = ",".join(faces.keys())
    return root

# ---------- karakter hantu desa tetap (perintah Yang Mulia
# 20 Des 2026 20:07 WIB: pocong + kuntilanak) ----------
# Gaya Asal Mula sama: kepala bulat besar garis tepi hitam, badan
# kecil, rig root>badan/kepala/lengan_*/kaki_* (kaki kosong:
# pocong tertutup kain, kuntilanak tertutup gaun melayang).
# Root HANTU_* (bukan AM_*) supaya tidak ikut hitungan 27
# penduduk/pakaian. Di blend koleksi Aset_Hantu_Desa, hide_render
# bawaan True: hantu hanya tampil bila cerita membutuhkannya
# (seperti sarung). Animasi: pocong melompat (gerak_pocong),
# kuntilanak melayang (gerak_kuntilanak); wajah seram statis,
# tertawa/lip-sync penduduk tidak berlaku.
def _mat_pucat(name, color, emisi=0.22):
    m = mat(name, color, 0.6)
    bs = [n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED'][0]
    bs.inputs["Emission Color"].default_value = (1, 1, 1, 1)
    bs.inputs["Emission Strength"].default_value = emisi
    return m

def buat_pocong(pos=(-2.6, -4.6), rot=0.0, skala=1.0):
    """Pocong: kain putih kusam ikatan kepala/dada/perut/kaki,
    simpul di atas kepala, wajah hijau pucat mata cekung hitam,
    alis marah, mulut terbuka gelap, lengan stick menyilang
    terikat di perut, kain sampai tanah (tanpa kaki terlihat)."""
    root = empty("HANTU_pocong", None, (pos[0], pos[1], 0))
    root.rotation_euler = (0, 0, rot); root.scale = (skala,)*3
    badan = empty("badan", root, (0, 0, 0.55))
    kain = mat_noise("AM_KainPocong", (0.94, 0.93, 0.87),
                     (0.76, 0.74, 0.66), scale=2.0)
    tali = mat("AM_TaliPocong", (0.52, 0.40, 0.26), 0.95)
    _bs = [n for n in kain.node_tree.nodes if n.type == 'BSDF_PRINCIPLED'][0]
    _bs.inputs["Emission Color"].default_value = (0.9, 0.92, 0.85, 1)
    _bs.inputs["Emission Strength"].default_value = 0.18
    kain_badan = cone("kain_pocong", badan, (0, 0, -0.02),
                      0.31, 0.235, 1.02, kain, scale=(1, 0.82, 1))
    outline_of(kain_badan, badan, 1.0175)
    torso = sphere("torso", badan, (0, 0, 0.30), (0.26, 0.20, 0.26), kain)
    outline_of(torso, badan, 1.02)
    # lipatan kain vertikal di permukaan depan
    abu = mat("AM_LipatanKain", (0.62, 0.60, 0.54), 0.95)
    for fx in (-0.13, 0.0, 0.13):
        pts = []
        for fz in (0.38, 0.05, -0.28, -0.48):
            r = 0.235 + (0.49 - fz) / 1.02 * 0.075
            pts.append((fx, -0.82 * math.sqrt(max(r*r - fx*fx, 0.001)) - 0.004, fz))
        curve("lipatan_kain", badan, pts, 0.007, abu)
    # lengan menyilang terikat di perut (di depan kain)
    for side, sx in (("kiri", -1), ("kanan", 1)):
        arm = empty("lengan_"+side, badan, (0.20*sx, 0, 0.36))
        cyl("lengan_stick", badan, (0, -0.255, -0.02), 0.027, 0.52,
            BLACK, rot=(0, math.radians(58*sx), 0))
        sphere("tangan", badan, (-0.21*sx, -0.265, -0.155),
               (0.045, 0.045, 0.05), _mat_pucat("AM_KulitPocong",
               (0.80, 0.87, 0.74)), 14)
        empty("kaki_"+side, root, (0.10*sx, 0, 0.55))
    # ikatan tali dada, perut (menimpa lengan), dan kaki
    for tz, tr in ((0.22, 0.262), (-0.05, 0.285), (-0.42, 0.312)):
        cyl("tali_ikatan", badan, (0, 0, tz), tr, 0.055, tali,
            scale=(1, 0.82, 1))
        box("simpul_tali", badan, (0.10, -0.82*tr - 0.01, tz),
            (0.07, 0.03, 0.05), tali, rot=(0, 0, math.radians(20)))
    kepala = empty("kepala", badan, (0, 0, 0.71))
    hood = sphere("kain_kepala", kepala, (0, 0.03, 0),
                  (0.40, 0.40, 0.42), kain, 40)
    outline_of(hood, kepala, 1.0175)
    kulit = _mat_pucat("AM_KulitPocong", (0.80, 0.87, 0.74))
    sphere("wajah_pocong", kepala, (0, -0.16, -0.02),
           (0.30, 0.26, 0.33), kulit, 32)
    for sx in (-1, 1):  # mata cekung hitam + alis marah
        sphere("mata_cekung", kepala, (0.11*sx, -0.395, 0.04),
               (0.066, 0.025, 0.096), BLACK, 16)
        box("alis_marah", kepala, (0.115*sx, -0.40, 0.175),
            (0.10, 0.02, 0.028), BLACK, rot=(0, 0, math.radians(-38*sx)))
    sphere("hidung", kepala, (0, -0.42, -0.05), (0.02, 0.02, 0.03), BLACK, 12)
    sphere("mulut_terbuka", kepala, (0, -0.40, -0.18),
           (0.070, 0.025, 0.095), BLACK, 20)
    sphere("mulut_dalam", kepala, (0, -0.42, -0.20),
           (0.042, 0.014, 0.055), mat("AM_MulutGelap", (0.35, 0.06, 0.08), 0.7), 16)
    # ikatan + simpul kain di atas kepala (ciri pocong)
    cyl("tali_kepala", kepala, (0, 0, 0.30), 0.335, 0.06, tali,
        scale=(1, 0.95, 1))
    sphere("simpul_kepala", kepala, (0, 0, 0.45), (0.10, 0.10, 0.09), kain, 18)
    cone("ujung_simpul", kepala, (0.05, 0, 0.56), 0.07, 0.02, 0.16, kain,
         rot=(0, math.radians(-18), 0))
    root["hantu"] = "pocong"; root["pakaian"] = "hantu"
    return root

def buat_kuntilanak(pos=(-1.2, -4.9), rot=0.0, skala=1.0):
    """Kuntilanak: gaun putih panjang mekar sampai dekat tanah,
    rambut hitam panjang menutupi punggung + dua helai depan,
    wajah putih pucat mata hitam titik merah, mulut merah gelap
    kecil, lengan stick tangan pucat kuku panjang, melayang
    (tanpa kaki terlihat)."""
    root = empty("HANTU_kuntilanak", None, (pos[0], pos[1], 0))
    root.rotation_euler = (0, 0, rot); root.scale = (skala,)*3
    badan = empty("badan", root, (0, 0, 0.55))
    gaun_m = mat_noise("AM_GaunKuntilanak", (0.96, 0.95, 0.93),
                       (0.82, 0.81, 0.78), scale=2.0)
    _bs = [n for n in gaun_m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED'][0]
    _bs.inputs["Emission Color"].default_value = (0.92, 0.94, 1.0, 1)
    _bs.inputs["Emission Strength"].default_value = 0.15
    gaun = cone("gaun", badan, (0, 0, -0.02), 0.43, 0.22, 1.02,
                gaun_m, scale=(1, 0.85, 1))
    outline_of(gaun, badan, 1.015)
    torso = sphere("torso", badan, (0, 0, 0.32), (0.25, 0.19, 0.27), gaun_m)
    outline_of(torso, badan, 1.02)
    cyl("kerah_renda", badan, (0, 0, 0.50), 0.16, 0.07,
        mat("AM_RendaPutih", (0.98, 0.97, 0.94), 0.9), scale=(1, 0.85, 1))
    kulit = _mat_pucat("AM_KulitKuntilanak", (0.96, 0.94, 0.92), 0.35)
    for side, sx in (("kiri", -1), ("kanan", 1)):
        cone("lengan_baju", badan, (0.24*sx, 0, 0.34), 0.085, 0.11,
             0.22, gaun_m, rot=(0, math.radians(24*sx), 0))
        arm = empty("lengan_"+side, badan, (0.20*sx, 0, 0.36))
        cyl("lengan_stick", arm, (0.06*sx, 0, -0.27), 0.026, 0.58,
            BLACK, rot=(0, math.radians(12*sx), 0))
        sphere("tangan", arm, (0.12*sx, -0.01, -0.56),
               (0.045, 0.045, 0.055), kulit, 14)
        for ki in (-1, 0, 1):  # kuku panjang
            cone("kuku", arm, (0.12*sx + 0.028*ki, -0.035, -0.66),
                 0.009, 0.001, 0.11, kulit, rot=(math.pi, 0, 0))
        empty("kaki_"+side, root, (0.10*sx, 0, 0.55))
    kepala = empty("kepala", badan, (0, 0, 0.71))
    head = sphere("kepala_bulat", kepala, (0, 0, 0),
                  (0.385, 0.385, 0.395), kulit, 40)
    outline_of(head, kepala, 1.02)
    sphere("rambut", kepala, (0, 0.07, 0.14), (0.42, 0.42, 0.38), BLACK)
    cyl("poni", kepala, (0, 0.02, 0.22), 0.41, 0.17, BLACK,
        scale=(1, 0.97, 1))
    belakang = box("rambut_belakang", kepala, (0, 0.34, -0.38),
                   (0.54, 0.14, 0.92), BLACK)
    outline_of(belakang, kepala, 1.015)
    cone("ujung_rambut", kepala, (0, 0.34, -0.92), 0.24, 0.03, 0.22,
         BLACK, rot=(math.pi, 0, 0), scale=(1.1, 0.35, 1))
    for sx in (-1, 1):  # helai rambut depan membingkai wajah
        box("rambut_depan", kepala, (0.315*sx, -0.18, -0.32),
            (0.13, 0.09, 0.78), BLACK, rot=(0, 0, math.radians(4*sx)))
        cone("ujung_helai", kepala, (0.33*sx, -0.18, -0.78),
             0.055, 0.008, 0.16, BLACK, rot=(math.pi, 0, 0),
             scale=(1, 0.6, 1))
    merah = _mat_pucat("AM_MerahMata", (0.75, 0.05, 0.08), 0.55)
    for sx in (-1, 1):
        sphere("mata_hitam", kepala, (0.115*sx, -0.365, 0.03),
               (0.046, 0.020, 0.068), BLACK, 16)
        sphere("titik_merah", kepala, (0.115*sx, -0.385, 0.03),
               (0.023, 0.010, 0.023), merah, 10)
        box("alis_seram", kepala, (0.115*sx, -0.375, 0.155),
            (0.085, 0.016, 0.020), BLACK, rot=(0, 0, math.radians(-18*sx)))
    sphere("hidung", kepala, (0, -0.385, -0.04), (0.018, 0.018, 0.026), BLACK, 12)
    sphere("mulut_merah", kepala, (0, -0.375, -0.17),
           (0.045, 0.020, 0.062), mat("AM_MulutGelap", (0.40, 0.05, 0.09), 0.6), 16)
    box("jejak_merah", kepala, (0.115, -0.372, -0.085),
        (0.016, 0.010, 0.11), mat("AM_MulutGelap", (0.40, 0.05, 0.09), 0.6))
    root["hantu"] = "kuntilanak"; root["pakaian"] = "hantu"
    return root

def gerak_pocong(root, t, lompat_per_detik=1.4):
    """Pocong melompat: root naik-turun + badan miring ke depan
    saat melompat, kepala bergoyang kecil. Posisi xy diatur
    produksi (maju sebanding lompatan, kontinu antar-shot)."""
    fase = (t * lompat_per_detik) % 1.0
    root.location.z = 0.16 * math.sin(math.pi * fase) ** 2
    d = _parts(root)
    if "badan" in d:
        d["badan"].rotation_euler.x = math.radians(
            6 + 7 * math.sin(math.pi * fase) ** 2)
    if "kepala" in d:
        d["kepala"].rotation_euler.z = math.radians(
            4 * math.sin(2 * math.pi * fase) ** 2 - 2)
    return root.location.z

def gerak_kuntilanak(root, t):
    """Kuntilanak melayang: root naik-turun pelan, badan condong
    halus, lengan terangkat bergoyang, kepala miring seram."""
    root.location.z = 0.14 + 0.05 * math.sin(t * 1.7)
    d = _parts(root)
    if "badan" in d:
        d["badan"].rotation_euler.x = math.radians(4 + 2 * math.sin(t * 1.3))
    if "kepala" in d:
        d["kepala"].rotation_euler.z = math.radians(9 + 3 * math.sin(t * 0.9))
    for side, sx in (("lengan_kiri", -1), ("lengan_kanan", 1)):
        if side in d:
            d[side].rotation_euler.y = math.radians(
                sx * (16 + 6 * math.sin(t * 1.9 + sx)))
            d[side].rotation_euler.x = math.radians(
                -30 + 7 * math.sin(t * 1.5))
    return root.location.z

# ---------- pemakaman tua ujung kampung (perintah Yang Mulia
# 20 Des 2026 20:10 WIB) ----------
# Puluhan makam + beberapa beringin tua, aset permanen desa
# tetap koleksi Aset_Pemakaman_Tua di ujung tenggara kampung
# (pusat 20,-40; dekat sungai timur, jauh dari rumah). Anti-
# tembus: makam grid berjarak, jalan setapak tengah bebas
# makam, beringin di sudut luar grid makam, pagar keliling
# dengan gerbang barat. Pocong/kuntilanak tinggal di sini
# (hide_render bawaan, tampil bila cerita membutuhkannya).
# Beringin pemakaman HARUS sama dengan beringin yang sudah ada
# sebelumnya (Yang Mulia 20 Des 2026 20:52 WIB): salinan persis
# beringin landmark desa di (-4,-2), bukan pohon buatan baru.
BERINGIN_ASLI = ("beringin", "beringin.001", "beringin.002",
                 "beringin.003")
_BERINGIN_NAMA = {"beringin": "gumpalan_daun",
                  "beringin.001": "daun_lebat",
                  "beringin.002": "batang_akar",
                  "beringin.003": "akar_gantung_asli"}

def buat_beringin_asli(parent, loc, skala=0.62, rotz=0.0,
                       nama="beringin_tua"):
    """Salinan persis beringin landmark desa tetap (-4,-2):
    gumpalan daun AM_DaunGelap + daun lebat AM_DaunHijau +
    batang/akar AM_Batang + akar gantung asli + akar gantung
    tambahan beringin_kanopi_am. Mesh data BERBAGI dengan
    pohon aslinya (linked duplicate, bentuk/material identik),
    hanya skala diperkecil agar muat di sudut pemakaman dan
    rotasi dibedakan tiap pohon. loc lokal terhadap parent."""
    from mathutils import Matrix, Vector
    sumber = [bpy.data.objects[n] for n in BERINGIN_ASLI]
    kanopi = bpy.data.objects.get("beringin_kanopi_am")
    if kanopi:
        sumber += list(kanopi.children)
    pusat = Vector((-4.04, -2.05, 0.0))  # pangkal landmark
    grup = empty(nama, parent, loc)
    bpy.context.view_layer.update()
    target = grup.matrix_world.translation.copy()
    M = (Matrix.Translation(target)
         @ Matrix.Rotation(rotz, 4, 'Z')
         @ Matrix.Scale(skala, 4)
         @ Matrix.Translation(-pusat))
    for src in sumber:
        o = src.copy()  # data mesh berbagi persis dengan asli
        o.name = nama + "_" + _BERINGIN_NAMA.get(
            src.name, src.name.split('.')[0])
        bpy.context.collection.objects.link(o)
        o.parent = grup
        o.matrix_parent_inverse = grup.matrix_world.inverted()
        o.matrix_world = M @ src.matrix_world
        o.hide_render = False
        o.hide_viewport = False
        o["sumber_beringin"] = src.name
    grup["sumber"] = "beringin landmark desa (-4,-2)"
    grup["skala"] = skala
    return grup

def buat_pemakaman_tua(pusat=(20.0, -40.0)):
    """Pemakaman tua: tanah gelap berpagar kayu, 36 makam
    gundukan + nisan batu/kayu sebagian miring/patah + bunga
    tabur, jalan setapak tengah, papan nama, 4 beringin asli desa,
    semak dan rumput liar. Root PEMAKAMAN_tua di pusat area;
    semua isi koordinat lokal terhadap root."""
    import random
    rng = random.Random(20)
    root = empty("PEMAKAMAN_tua", None, (pusat[0], pusat[1], 0))
    tanah = mat_noise("AM_TanahPemakaman", (0.30, 0.34, 0.20),
                      (0.20, 0.24, 0.14), scale=1.6)
    box("tanah_pemakaman", root, (0, 0, 0.03), (13.0, 9.6, 0.06), tanah)
    setapak = mat_noise("AM_SetapakPemakaman", (0.45, 0.36, 0.26),
                        (0.34, 0.27, 0.19), scale=2.2)
    box("setapak_tengah", root, (0, 0, 0.065), (1.3, 9.6, 0.03), setapak)
    box("setapak_gerbang", root, (-3.6, 0, 0.065), (7.2, 1.2, 0.03), setapak)
    # pagar kayu tua keliling, gerbang di sisi barat (x=-6,5)
    kayu = mat_noise("AM_KayuPagarTua", (0.42, 0.32, 0.22),
                     (0.30, 0.22, 0.15), scale=2.5)
    def pagar(x0, y0, x1, y1):
        panjang = math.hypot(x1-x0, y1-y0)
        n = max(2, int(panjang / 1.3) + 1)
        for i in range(n):
            t = i / (n - 1)
            box("tiang_pagar", root,
                (x0 + (x1-x0)*t, y0 + (y1-y0)*t, 0.42),
                (0.09, 0.09, 0.84), kayu,
                rot=(math.radians(rng.uniform(-3, 3)), 0, 0))
        for rz in (0.30, 0.62):
            rel = box("rel_pagar", root,
                      ((x0+x1)/2, (y0+y1)/2, rz),
                      (panjang, 0.05, 0.09), kayu)
            rel.rotation_euler.z = math.atan2(y1-y0, x1-x0)
    pagar(-6.5, -4.8, 6.5, -4.8); pagar(6.5, -4.8, 6.5, 4.8)
    pagar(6.5, 4.8, -6.5, 4.8)
    pagar(-6.5, 4.8, -6.5, 0.75); pagar(-6.5, -0.75, -6.5, -4.8)
    for gy in (-0.75, 0.75):  # tiang gerbang lebih tinggi
        box("tiang_gerbang", root, (-6.5, gy, 0.65), (0.14, 0.14, 1.3), kayu)
    # papan nama di gerbang
    box("papan_nama", root, (-6.62, 0, 1.22), (0.06, 1.9, 0.42), kayu)
    teks = bpy.data.curves.new("papan_teks", 'FONT')
    teks.body = "PEMAKAMAN TUA"; teks.align_x = 'CENTER'
    teks.align_y = 'CENTER'; teks.size = 0.24; teks.extrude = 0.012
    tobj = bpy.data.objects.new("papan_teks", teks)
    bpy.context.collection.objects.link(tobj)
    tobj.parent = root
    tobj.location = (-6.67, 0, 1.22)
    tobj.rotation_euler = (math.radians(90), 0, math.radians(-90))
    teks.materials.append(mat("AM_TeksPapan", (0.95, 0.90, 0.75), 0.9))
    # puluhan makam: grid dua sisi setapak, jitter + miring tua
    batu = mat_noise("AM_NisanBatu", (0.62, 0.63, 0.60),
                     (0.45, 0.46, 0.44), scale=3.0)
    gundukan_m = mat_noise("AM_GundukanMakam", (0.38, 0.30, 0.20),
                           (0.26, 0.20, 0.13), scale=2.6)
    bunga_warna = [(0.95, 0.75, 0.20), (0.92, 0.45, 0.55),
                   (0.95, 0.93, 0.88), (0.85, 0.30, 0.25)]
    jumlah = 0
    for kolom_x in (-5.2, -3.55, -1.9, 1.9, 3.55, 5.2):
        for baris in range(6):
            mx = kolom_x + rng.uniform(-0.14, 0.14)
            my = -3.75 + baris * 1.5 + rng.uniform(-0.13, 0.13)
            grup = empty("makam", root, (mx, my, 0.06))
            grup.rotation_euler.z = math.radians(rng.uniform(-7, 7))
            sphere("gundukan", grup, (0, 0, 0.02), (0.42, 0.62, 0.17),
                   gundukan_m, 20)
            patah = rng.random() < 0.22
            tinggi = rng.uniform(0.30, 0.42) if patah else rng.uniform(0.5, 0.68)
            nisan_m = kayu if rng.random() < 0.4 else batu
            box("nisan_kepala", grup, (0, 0.52, tinggi/2),
                (0.36, 0.08, tinggi), nisan_m,
                rot=(math.radians(rng.uniform(-9, 9)), 0,
                     math.radians(rng.uniform(-6, 6))))
            sphere("nisan_atas", grup, (0, 0.52, tinggi),
                   (0.18, 0.045, 0.09), nisan_m, 14)
            box("nisan_kaki", grup, (0, -0.52, 0.14), (0.30, 0.07, 0.28),
                nisan_m, rot=(math.radians(rng.uniform(-8, 8)), 0, 0))
            if rng.random() < 0.55:  # bunga tabur di gundukan
                for _ in range(7):
                    sphere("bunga_tabur", grup,
                           (rng.uniform(-0.22, 0.22),
                            rng.uniform(-0.35, 0.35), 0.17),
                           (0.035, 0.035, 0.025),
                           mat("AM_BungaTabur", rng.choice(bunga_warna), 0.9), 8)
            if rng.random() < 0.5:  # rumput liar di sisi makam
                for _ in range(3):
                    cone("rumput_liar", grup,
                         (rng.choice((-0.5, 0.5)) + rng.uniform(-0.08, 0.08),
                          rng.uniform(-0.5, 0.5), 0.16),
                         0.09, 0.01, 0.32,
                         mat("AM_RumputLiar", (0.22, 0.45, 0.20), 0.95))
            jumlah += 1
    # beringin tua di sudut-sudut, di luar grid makam
    # beringin sudut = salinan beringin landmark desa (20:52)
    buat_beringin_asli(root, (-5.9, 4.1, 0), skala=0.66, rotz=0.6)
    buat_beringin_asli(root, (5.9, 4.2, 0), skala=0.58, rotz=2.1)
    buat_beringin_asli(root, (6.0, -4.1, 0), skala=0.70, rotz=4.0)
    buat_beringin_asli(root, (-6.0, -4.2, 0), skala=0.52, rotz=5.3)
    # semak nyata + batu nisan roboh + lilin kecil di setapak
    buat_semak_nyata("semak_pemakaman_barat", (pusat[0]-6.1, pusat[1]+2.6, 0),
                     radius=0.5, tinggi=0.65, seed=31)
    buat_semak_nyata("semak_pemakaman_timur", (pusat[0]+6.1, pusat[1]-2.4, 0),
                     radius=0.55, tinggi=0.7, seed=37)
    box("nisan_roboh", root, (1.15, -3.3, 0.10), (0.36, 0.55, 0.08), batu,
        rot=(0, 0, math.radians(24)))
    lilin_m = _mat_pucat("AM_LilinMakam", (1.0, 0.72, 0.30), 1.6)
    for lx, ly in ((-0.85, -2.2), (0.85, 0.6), (-0.85, 3.1)):
        cyl("lilin", root, (lx, ly, 0.12), 0.045, 0.12,
            mat("AM_BadanLilin", (0.94, 0.90, 0.80), 0.8))
        sphere("api_lilin", root, (lx, ly, 0.23), (0.028, 0.028, 0.05),
               lilin_m, 10)
    root["makam"] = jumlah
    return root

# identitas 13 penduduk dipertahankan (LOKATIONS.md)
# posisi diaudit anti-tembus/tumpang-tindih 18 Des: Lurah keluar dari dalam
# balai ke teras, Wati keluar dari meja los, Haji menjauh dinding mushola,
# Darto menjauh bangku warung, Rina menjauh los, Budi menjauh Yati
CHARACTERS = [
 dict(nama="rahmat", pakaian="pria", pos=(-12.0,3.7), rot=math.radians(35), kepala_tutup="caping",
      baju=(0.16,0.55,0.30), motif_warna=(0.10,0.40,0.20), motif="kotak"),
 dict(nama="sari", pakaian="wanita", pos=(-8.1,0.8), rot=math.radians(-25), kepala_tutup="jilbab",
      topi_warna=(0.45,0.25,0.70), baju=(0.10,0.60,0.60), motif_warna=(0.08,0.45,0.45), motif="titik"),
 dict(nama="darto", pakaian="pria", pos=(2.7,-5.9), rot=math.radians(-20), kepala_tutup="peci",
      baju=(0.35,0.75,0.30), motif_warna=(0.20,0.55,0.18), motif="garis"),
 dict(nama="yati", pakaian="wanita", pos=(6.3,-6.2), rot=math.radians(-15), kepala_tutup="sanggul",
      baju=(0.55,0.30,0.75), motif_warna=(0.95,0.80,0.30), motif="titik", rok=(0.45,0.22,0.60)),
 dict(nama="budi", pakaian="pria", pos=(7.7,-6.1), rot=math.radians(20), kepala_tutup="caping",
      baju=(0.95,0.55,0.15), motif_warna=(0.80,0.40,0.08), motif="kotak"),
 dict(nama="wati", pakaian="wanita", pos=(-3.9,-7.2), rot=math.radians(60), kepala_tutup="topi_cap",
      topi_warna=(0.08,0.14,0.38), baju=(0.15,0.45,0.85), motif_warna=(0.10,0.30,0.65), motif="garis"),
 dict(nama="lastri", pakaian="wanita", pos=(8.2,-16.4), rot=math.radians(-20), kepala_tutup="rambut_panjang",
      baju=(0.95,0.55,0.70), motif_warna=(0.98,0.85,0.90), motif="titik", rok=(0.85,0.40,0.55)),
 dict(nama="slamet", pakaian="pria", pos=(10.4,-19.6), rot=math.radians(25), kepala_tutup="caping",
      baju=(0.55,0.38,0.22), motif_warna=(0.40,0.26,0.14), motif="kotak"),
 dict(nama="lurah", pakaian="pria", pos=(9.8,26.2), rot=math.radians(-25), kepala_tutup="topi_cap",
      topi_warna=(0.08,0.14,0.38), baju=(0.10,0.22,0.55), motif_warna=(0.85,0.85,0.90), motif="garis"),
 dict(nama="agus", pakaian="pria", pos=(0.8,14), rot=math.radians(180), kepala_tutup="caping",
      baju=(0.75,0.85,0.25), motif_warna=(0.45,0.65,0.15), motif="kotak"),
 dict(nama="haji", pakaian="pria", pos=(7.0,35.6), rot=math.radians(-40), kepala_tutup="topi_cap",
      topi_warna=(0.95,0.95,0.92), baju=(0.95,0.94,0.90), motif_warna=(0.75,0.78,0.72), motif="garis"),
 dict(nama="rina", pakaian="wanita", pos=(4.7,-7.0), rot=math.radians(-50), skala=0.68, kepala_tutup="rambut_panjang",
      baju=(0.85,0.20,0.20), motif_warna=(0.98,0.85,0.85), motif="titik", rok=(0.70,0.15,0.25)),
 dict(nama="joko", pakaian="pria", pos=(-13,7.5), rot=math.radians(50), skala=0.68, kepala_tutup="rambut",
      baju=(0.15,0.65,0.70), motif_warna=(0.10,0.45,0.55), motif="kotak"),
 # Pak Salim (21 Des 2026, dari video referensi pengguna): topi cap
 # gelap POLOS (tanpa lampu/hiasan, koreksi 01:54), kemeja biru
 # kotak-kotak, celana panjang navy; petani kebun
 dict(nama="pak_salim", pakaian="pria", pos=(3.4,-12.5), rot=math.radians(-65),
      kepala_tutup="topi_polos", topi_warna=(0.05,0.09,0.22),
      baju=(0.10,0.25,0.55), motif_warna=(0.40,0.60,0.90), motif="kotak",
      celana={"base": (0.08,0.10,0.22), "accent": (0.95,0.55,0.10)},
      wajah_putih_bersih=True),
]

# ---------- pose (dipakai ulang skrip animasi/still) ----------
def _parts(root):
    d = {c.name.split('.')[0]: c for c in root.children_recursive}
    return d
def set_expr(root, expr):
    for c in root.children_recursive:
        if c.name.startswith("wajah_"):
            on = c.name.split('.')[0] == "wajah_"+expr
            for o in [c]+list(c.children_recursive):
                o.hide_render = not on; o.hide_viewport = not on
def pose_berdiri(root):
    d=_parts(root)
    for k in ("lengan_kiri","lengan_kanan","kaki_kiri","kaki_kanan","kepala","badan"):
        d[k].rotation_euler=(0,0,0)
    d["badan"].location=(0,0,0.55); d["badan"].scale=(1,1,1)
    for grup in ("sarung_grup", "rok_grup", "celana_grup"):
        if grup in d:  # pakaian tegak lurus saat berdiri
            d[grup].location=(0,0,0)
            d[grup].rotation_euler=(0,0,0)
            d[grup].scale=(1,1,1)
    # lengan sedikit menjauh badan supaya tangan stick tidak
    # menembus sisi sarung/rok bermotif (anti-tembus)
    d["lengan_kiri"].rotation_euler=(0,math.radians(13),0)
    d["lengan_kanan"].rotation_euler=(0,math.radians(-13),0)
    d["lengan_kiri"].location=(-0.20,0,0.36); d["lengan_kanan"].location=(0.20,0,0.36)
    d["kaki_kiri"].location=(-0.10,0,0.55); d["kaki_kanan"].location=(0.10,0,0.55)
    for k in ("siku_kiri","siku_kanan","lutut_kiri","lutut_kanan"):
        if k in d: d[k].rotation_euler=(0,0,0)
    set_expr(root,"senyum")
# KUNCI SIKU (Yang Mulia 22 Des 2026, Pak Rusli: "setelah di
# rigging sikunya seperti patah"): siku HANYA menekuk searah
# wajar ke depan (rotasi x negatif kecil), tidak pernah
# menyamping/berbalik. Rentang -22..0 derajat; gestur biasa
# -6..-16 supaya lengan satu garis luwes seperti referensi.
# Semua gerak_*/pose produksi wajib lewat kunci ini; audit
# sudut bahu-siku-tangan semua frame membuktikan <=22 derajat.
# DIPERBARUI 25 Des 2026 (gerak cekatan disetujui): rentang
# -100..0 searah alami; audit frame membuktikan tekuk searah
# saja, polos tanpa bola, tidak menyamping/berbalik.
SIKU_MIN, SIKU_MAKS = -100.0, 0.0
def kunci_siku(root, kiri=None, kanan=None):
    d=_parts(root)
    for side, nilai in (("kiri",kiri),("kanan",kanan)):
        k="siku_"+side
        if k not in d: continue
        x = math.degrees(d[k].rotation_euler.x) if nilai is None else nilai
        d[k].rotation_euler=(math.radians(max(SIKU_MIN,min(SIKU_MAKS,x))),0,0)
def pose_jalan(root, fase=0.6):
    """fase -1..1: kaki+ lengan bergantian."""
    pose_berdiri(root); d=_parts(root)
    d["kaki_kiri"].rotation_euler=(math.radians(32*fase),0,0)
    d["kaki_kanan"].rotation_euler=(math.radians(-32*fase),0,0)
    d["lengan_kiri"].rotation_euler=(math.radians(-26*fase),math.radians(11),math.radians(6))
    d["lengan_kanan"].rotation_euler=(math.radians(26*fase),math.radians(-11),math.radians(-6))
    d["badan"].location=(0,0,0.55+0.02*abs(fase))
def pose_tertawa(root):
    pose_berdiri(root); d=_parts(root); set_expr(root,"tertawa")
    # pivot tetap di bahu, hanya rotasi (bola bahu menutup sambungan)
    d["lengan_kiri"].rotation_euler=(math.radians(-14),math.radians(120),0)
    d["lengan_kanan"].rotation_euler=(math.radians(-14),math.radians(-120),0)
    d["kepala"].rotation_euler=(math.radians(-10),0,math.radians(6))
    d["badan"].scale=(1.06,1.06,0.96)
def pose_menangis(root):
    pose_berdiri(root); d=_parts(root); set_expr(root,"menangis")
    # pivot tetap di bahu, hanya rotasi (bola bahu menutup sambungan)
    d["lengan_kiri"].rotation_euler=(math.radians(-118),math.radians(-24),0)
    d["lengan_kanan"].rotation_euler=(math.radians(-118),math.radians(24),0)
    d["kepala"].rotation_euler=(math.radians(14),0,0)
def pose_duduk(root, tinggi_dudukan=0.45):
    """Duduk di bangku/kursi/tepi parit, TIDAK menembus dudukan.

    Konvensi (diperbaiki 20 Des 2026, teguran Pak Darto duduk menembus
    bangku): tinggi_dudukan = tinggi permukaan atas dudukan di atas
    origin root; root ditaruh di TEPI DEPAN dudukan (pantat di papan,
    kaki stick bebas di depan papan, bukan di tengah papan).
    Terukur dari rig: dasar torso+garis tepi = badan.z-0,166, jadi
    badan.z = tinggi+0,15 membuat pantat kontak tenggelam 0,016 saja
    (rumus lama +0,24 membuat torso melayang / ditimpa manual sampai
    menembus papan). Pivot kaki tinggi+0,11 miring -32 derajat:
    telapak menyentuh tanah untuk dudukan ~0,37-0,45 di atas root
    yang originnya di tanah; garis kaki sudah di depan tepi papan
    saat melewati tinggi papan, jadi tidak memotong papan."""
    pose_berdiri(root); d=_parts(root)
    d["badan"].location=(0,0.10,tinggi_dudukan+0.15)
    for grup in ("sarung_grup", "rok_grup"):
        if grup in d:
            # kain miring menutupi paha: ujung bawah depan menjuntai
            # di depan papan, ujung belakang terangkat di atas papan
            # supaya kain tidak menembus bangku (anti-tembus).
            # Celana panjang ikut pivot kaki, tidak perlu dimiringkan.
            d[grup].location=(0,-0.03,0.08)
            d[grup].rotation_euler=(math.radians(-22),0,0)
    d["kaki_kiri"].location=(-0.11,-0.12,tinggi_dudukan+0.11)
    d["kaki_kanan"].location=(0.11,-0.12,tinggi_dudukan+0.11)
    d["kaki_kiri"].rotation_euler=(math.radians(-32),0,0)
    d["kaki_kanan"].rotation_euler=(math.radians(-32),0,0)

# ---------- gerak hidup gaya referensi Asal Mula (19 Des 2026) ----------
# Perintah pengguna: luwes, lugas, tidak kaku, ekspresif — seperti video
# pepaya Asal Mula. Prinsip dari frame referensi: seluruh badan ikut
# bergerak (condong + bob), kepala miring mengikuti aksi dengan jeda
# (secondary motion), lengan berayun berlawanan kaki, ada antisipasi
# (merunduk sebelum aksi) dan follow-through, ekspresi wajah berganti
# mengikuti emosi. Semua fungsi menerima t = detik, dipanggil tiap frame
# oleh skrip animasi; posisi maju root diatur pemanggil (kontinu antar-shot).
#
# ATURAN GERAK HALUS (Yang Mulia 20 Des 2026 22:12 WIB, menggantikan
# pose-to-pose menyentak): "lain kali gerakan karakter jangan
# patah-patah. Gerak halus mengalir antar pose, tetap lugas
# ekspresif, transisi lembut bukan menyentak." Pose kunci tetap jelas
# terbaca dan ekspresif, tetapi TIDAK ditahan beku lalu berpindah
# tegas 0,12-0,14 dtk / swap 1 frame. Produksi berikutnya WAJIB:
# - pakai waktu_halus() pengganti pose_tahan() untuk gestur siklik;
# - pakai pose_seq_halus()/gerak_pose_halus() untuk rangkaian pose,
#   transisi 0,35-0,60 dtk (bawaan 0,45) easing smootherstep;
# - selama "tahan" pose tetap ada gerak mikro napas/goyang;
# - pergantian fungsi gerak_* antar-beat dibaur pose_seq_halus,
#   bukan ganti pose seketika; ekspresi diskret berganti di tengah
#   transisi saat badan/kepala sudah bergerak mengalir.
TRANSISI_POSE_HALUS = 0.45
def _halus(x):  # easing smootherstep 0..1, turunan nol di kedua ujung
    x = max(0.0, min(1.0, x)); return x*x*x*(x*(x*6-15)+10)
def waktu_halus(t, periode=0.8, kekuatan=0.55):
    """Pengganti pose_tahan: waktu gestur mengalir terus, melambat di
    sekitar pose kunci dan mengalir lebih cepat di antaranya, tanpa
    berhenti beku dan tanpa lonjakan. Monoton, periodik persis di
    kelipatan periode, laju dibatasi 1-kekuatan .. 1+kekuatan."""
    k = math.floor(t / periode); u = t / periode - k
    return (k + u - kekuatan * math.sin(2 * math.pi * u)
            / (2 * math.pi)) * periode
def _campur_nilai(a, b, k):
    if isinstance(a, (tuple, list)):
        return tuple(x + (y - x) * k for x, y in zip(a, b))
    return a + (b - a) * k
def pose_seq_halus(seq, t, transisi=TRANSISI_POSE_HALUS):
    """Rangkaian pose [(durasi, params), ...] -> params frame ini.
    Tiap pose terbaca selama durasinya; transisi ke pose berikut
    dibaur smootherstep selama `transisi` detik terakhir segmen
    (dibatasi 80% durasi segmen terpendek yang terlibat), jadi
    gerakan mengalir antar-pose, tidak patah/menyentak. params =
    dict nilai numerik/tuple; kunci 'expr' (string) berganti di
    tengah transisi. Siklus berulang."""
    total = sum(max(0.05, d) for d, _ in seq)
    tt = t % total
    for i, (dur, params) in enumerate(seq):
        dur = max(0.05, dur)
        if tt < dur:
            berikut = seq[(i + 1) % len(seq)][1]
            tr = min(transisi, 0.8 * dur,
                     0.8 * max(0.05, seq[(i + 1) % len(seq)][0]))
            if tt <= dur - tr:
                return dict(params)
            k = _halus((tt - (dur - tr)) / tr)
            hasil = {}
            for kunci in set(params) | set(berikut):
                a, b = params.get(kunci), berikut.get(kunci)
                if a is None: hasil[kunci] = b
                elif b is None: hasil[kunci] = a
                elif isinstance(a, str): hasil[kunci] = b if k >= 0.5 else a
                else: hasil[kunci] = _campur_nilai(a, b, k)
            return hasil
        tt -= dur
    return dict(seq[-1][1])
def gerak_pose_halus(root, t, seq, transisi=TRANSISI_POSE_HALUS):
    """Terapkan pose_seq_halus ke rig. Kunci params yang dikenal
    (rotasi derajat): expr, badan_loc, badan_rot, badan_scale,
    kepala_rot, lengan_kiri_rot, lengan_kanan_rot, kaki_kiri_rot,
    kaki_kanan_rot. Gerak mikro napas/goyang selalu ditambah supaya
    pose yang terbaca tidak pernah beku patah."""
    p = pose_seq_halus(seq, t, transisi)
    pose_berdiri(root); d = _parts(root)
    set_expr(root, p.get("expr", "senyum"))
    napas = math.sin(t * 2 * math.pi * 0.28)
    loc = p.get("badan_loc", (0, 0, 0.55))
    d["badan"].location = (loc[0], loc[1], loc[2] + 0.008 * napas)
    rot = p.get("badan_rot", (0, 0, 0))
    d["badan"].rotation_euler = tuple(math.radians(v) for v in (
        rot[0], rot[1], rot[2] + 1.6 * math.sin(t * 0.9)))
    skala = p.get("badan_scale", (1, 1, 1))
    d["badan"].scale = (skala[0] * (1 + 0.012 * napas),
                        skala[1] * (1 + 0.012 * napas),
                        skala[2] * (1 - 0.010 * napas))
    for kunci, bagian in (("kepala_rot", "kepala"),
                          ("lengan_kiri_rot", "lengan_kiri"),
                          ("lengan_kanan_rot", "lengan_kanan"),
                          ("kaki_kiri_rot", "kaki_kiri"),
                          ("kaki_kanan_rot", "kaki_kanan")):
        if kunci in p:
            d[bagian].rotation_euler = tuple(
                math.radians(v) for v in p[kunci])
    return p

def gerak_diam_hidup(root, t, expr="senyum"):
    """Berdiri tapi hidup: napas, goyang halus, kepala menoleh pelan."""
    pose_berdiri(root); d=_parts(root); set_expr(root, expr)
    napas = math.sin(t*2*math.pi*0.28)
    d["badan"].location=(0,0,0.55+0.008*napas)
    d["badan"].scale=(1+0.012*napas,1+0.012*napas,1-0.010*napas)
    d["badan"].rotation_euler=(0,0,math.radians(1.6*math.sin(t*0.9)))
    d["kepala"].rotation_euler=(math.radians(2.5*math.sin(t*0.7+1.0)),
                                0, math.radians(4.0*math.sin(t*0.55)))
    ayun = math.sin(t*2*math.pi*0.28+0.6)
    d["lengan_kiri"].rotation_euler=(math.radians(5*ayun),math.radians(12),math.radians(4))
    d["lengan_kanan"].rotation_euler=(math.radians(-5*ayun),math.radians(-12),math.radians(-4))

def gerak_jalan(root, t, langkah_per_detik=1.0, expr="senyum", condong=7.0):
    """Jalan santai ~1 langkah/detik: kaki bergantian, lengan berlawanan,
    badan bob 2x per siklus + condong ke depan, kepala ikut bergoyang
    dengan jeda. Maju root = langkah_per_detik * panjang langkah (~0.55)."""
    pose_berdiri(root); d=_parts(root); set_expr(root, expr)
    f = t*langkah_per_detik*math.pi  # setengah siklus per langkah
    s, c = math.sin(f), math.cos(f)
    d["kaki_kiri"].rotation_euler=(math.radians(34*s),0,0)
    d["kaki_kanan"].rotation_euler=(math.radians(-34*s),0,0)
    d["lengan_kiri"].rotation_euler=(math.radians(-30*s),math.radians(11),math.radians(7))
    d["lengan_kanan"].rotation_euler=(math.radians(30*s),math.radians(-11),math.radians(-7))
    # lutut menekuk saat kaki mengayun ke depan, lurus saat menapak
    for k, ph in (("lutut_kiri", f), ("lutut_kanan", f+math.pi)):
        if k in d:
            d[k].rotation_euler=(math.radians(38*max(0.0, math.cos(ph))),0,0)
    for k in ("siku_kiri","siku_kanan"):
        if k in d: d[k].rotation_euler=(math.radians(-11-4*s),0,0)
    d["badan"].location=(0,0,0.55+0.015*(1+math.cos(2*f))-0.012)
    d["badan"].rotation_euler=(math.radians(-condong),0,math.radians(3.5*s))
    d["kepala"].rotation_euler=(math.radians(condong*0.55+3*math.sin(f-0.7)),
                                0, math.radians(-4.5*s))

def gerak_bicara(root, t, semangat=1.0, amp=None):
    """Bicara ekspresif: kepala mengangguk-miring mengikuti kata, satu
    lengan bergestur, badan condong ke lawan bicara. amp = amplitudo
    VO dialog frame ini (lip-sync 20 Des 20:02 WIB): mulut buka-tutup
    mengikuti kata; amp None/0 = mulut tertutup (narasi biasa)."""
    gerak_diam_hidup(root, t, "senyum"); d=_parts(root)
    set_lipsync(root, amp or 0.0)
    kata = math.sin(t*2*math.pi*1.7)
    d["kepala"].rotation_euler=(math.radians(5*kata*semangat),0,
                                math.radians(6*math.sin(t*2*math.pi*0.85)*semangat))
    d["badan"].rotation_euler=(math.radians(-5*semangat),0,math.radians(2*kata))
    d["lengan_kanan"].rotation_euler=(math.radians(-38-16*kata*semangat),
                                      math.radians(-18),math.radians(-14))
    d["lengan_kiri"].rotation_euler=(math.radians(8*kata),math.radians(12),math.radians(10))

def gerak_tertawa(root, t):
    """Tertawa: kepala mendongak bergoyang, lengan terangkat, perut
    bergoyang (squash), badan memantul kecil."""
    pose_berdiri(root); d=_parts(root); set_expr(root,"tertawa")
    set_lipsync(root, 0.0)   # tertawa tanpa gigi, bukan lip-sync
    g = math.sin(t*2*math.pi*2.6)
    d["kepala"].rotation_euler=(math.radians(-13+6*g),0,math.radians(7*math.sin(t*2*math.pi*1.3)))
    d["lengan_kiri"].rotation_euler=(math.radians(-20+10*g),math.radians(118),0)
    d["lengan_kanan"].rotation_euler=(math.radians(-20-10*g),math.radians(-118),0)
    d["badan"].location=(0,0,0.55+0.018*g*g)
    for k in ("siku_kiri","siku_kanan"):
        if k in d: d[k].rotation_euler=(math.radians(-13+6*g),0,0)
    d["badan"].scale=(1.05+0.03*g,1.05+0.03*g,0.95-0.03*g)

def gerak_menangis(root, t):
    """Menangis: tangan ke mata bergantian mengusap, bahu terguncang,
    kepala menunduk."""
    pose_berdiri(root); d=_parts(root); set_expr(root,"menangis")
    set_lipsync(root, 0.0)
    g = math.sin(t*2*math.pi*1.9)
    d["kepala"].rotation_euler=(math.radians(15+3*g),0,math.radians(3*math.sin(t*2*math.pi*0.95)))
    d["lengan_kiri"].rotation_euler=(math.radians(-118+9*g),math.radians(-24),0)
    d["lengan_kanan"].rotation_euler=(math.radians(-118-9*g),math.radians(24),0)
    d["badan"].location=(0,0,0.55+0.010*g)
    for k in ("siku_kiri","siku_kanan"):
        if k in d: d[k].rotation_euler=(math.radians(-20+6*g),0,0)
    d["badan"].scale=(1.02,1.02,0.97)

def gerak_kaget(root, t):
    """Kaget sesaat (t 0..0.8 dtk): antisipasi merunduk lalu melonjak,
    lengan terangkat, kepala mendongak; sesudahnya kembali diam hidup."""
    # kembali mengalir ke diam-hidup selama 0,45 dtk, tidak ganti
    # pose seketika di t=0,8 (aturan gerak halus 20 Des 22:12)
    if t > 1.25:
        gerak_diam_hidup(root, t, "kaget"); return
    pose_berdiri(root); d=_parts(root); set_expr(root,"kaget")
    lonjak = math.sin(_halus(min(t, 0.8)/0.8)*math.pi) \
        * (1 - _halus((t - 0.8) / TRANSISI_POSE_HALUS))
    d["badan"].location=(0,0,0.55+0.09*lonjak)
    d["badan"].rotation_euler=(math.radians(9*lonjak),0,0)
    d["kepala"].rotation_euler=(math.radians(-16*lonjak),0,math.radians(5*lonjak))
    d["lengan_kiri"].rotation_euler=(math.radians(-30*lonjak),math.radians(105*lonjak),0)
    d["lengan_kanan"].rotation_euler=(math.radians(-30*lonjak),math.radians(-105*lonjak),0)
    d["kaki_kiri"].rotation_euler=(math.radians(14*lonjak),0,0)
    d["kaki_kanan"].rotation_euler=(math.radians(-10*lonjak),0,0)

def gerak_menunjuk(root, t, expr="senyum"):
    """Menunjuk objek yang disebut narator: lengan lurus ke depan,
    badan berputar sedikit, kepala menoleh ke arah tunjukan."""
    gerak_diam_hidup(root, t, expr); d=_parts(root)
    denyut = math.sin(t*2*math.pi*1.4)
    # pemakai jilbab menunjuk keluar di bawah hem panel dada
    # (rx -68; baku -88 menembus kain, audit desa 23 Des:
    # satu-satunya sisa tembus 8 pemakai x pose menunjuk)
    berjilbab = any(c.name.split('.')[0].startswith("jilbab")
                    for c in root.children_recursive)
    rx_tunjuk = -68+4*denyut if berjilbab else -88+5*denyut
    d["lengan_kanan"].rotation_euler=(math.radians(rx_tunjuk),0,math.radians(-6))
    d["badan"].rotation_euler=(math.radians(-4),0,math.radians(-6))
    d["kepala"].rotation_euler=(math.radians(4),math.radians(-14),math.radians(-4))

def gerak_melambai(root, t, expr="senyum"):
    """Melambai: lengan kanan terangkat, siku menekuk, tangan
    bergoyang kiri-kanan; badan/kepala ikut halus."""
    gerak_diam_hidup(root, t, expr); d=_parts(root)
    g = math.sin(t*2*math.pi*2.2)
    # lambaian dari bahu (ayun y), siku tetap terkunci searah:
    # rotasi y siku membuat lengan bawah patah menyamping.
    # Pemakai jilbab: ayunan diarahkan sedikit depan-bawah
    # supaya stick bebas tepi bawah bola jilbab (Ep5 08b/08d)
    berjilbab = any(c.name.split('.')[0].startswith("jilbab")
                    for c in root.children_recursive)
    if berjilbab:
        d["lengan_kanan"].rotation_euler=(math.radians(-34+6*g),math.radians(-114+11*g),0)
    else:
        d["lengan_kanan"].rotation_euler=(math.radians(-26+8*g),math.radians(-122+18*g),0)
    if "siku_kanan" in d:
        d["siku_kanan"].rotation_euler=(math.radians(-12),0,0)
    d["kepala"].rotation_euler=(math.radians(3),0,math.radians(-6+3*g))
    d["badan"].rotation_euler=(0,0,math.radians(2.5*g))

def gerak_membungkuk(root, t, dalam=1.0, expr="senyum"):
    """Membungkuk bekerja (memetik/menanam): badan condong dalam,
    lengan meraih ke bawah bergantian, kepala mengikuti tangan."""
    pose_berdiri(root); d=_parts(root); set_expr(root, expr)
    raih = math.sin(t*2*math.pi*0.8)
    d["badan"].location=(0,0.06*dalam,0.55-0.10*dalam)
    d["badan"].rotation_euler=(math.radians(-38*dalam+4*raih),0,math.radians(4*raih))
    d["kepala"].rotation_euler=(math.radians(26*dalam),0,math.radians(-5*raih))
    d["lengan_kiri"].rotation_euler=(math.radians(-52*dalam+18*raih),math.radians(10),math.radians(8))
    d["lengan_kanan"].rotation_euler=(math.radians(-52*dalam-18*raih),math.radians(-10),math.radians(-8))
    d["kaki_kiri"].rotation_euler=(math.radians(10),0,0)
    d["kaki_kanan"].rotation_euler=(math.radians(-14),0,0)

def build_aset_sawah():
    """Aset tetap cerita sawah (18 Des 2026, still pematang): ikan kecil
    saluran + riak melingkar + burung sore + kunang-kunang. Dibangun sekali,
    tinggal di varian; posisi bawaan ikan di antara batu saluran
    (-10,05; 3,62) di tepi selatan gugus batu permukaan air z 0,06. Root bisa digeser/diputar untuk
    animasi (ikan berenang/berputar, riak membesar)."""
    if bpy.data.objects.get("ikan_kecil_saluran"):
        return bpy.data.objects["ikan_kecil_saluran"]
    col = bpy.data.collections.get("Aset_Sawah_AsalMula") or \
        bpy.data.collections.new("Aset_Sawah_AsalMula")
    if col.name not in [c.name for c in bpy.context.scene.collection.children]:
        bpy.context.scene.collection.children.link(col)
    def ke_koleksi(root):
        for o in [root]+list(root.children_recursive):
            for c in list(o.users_collection): c.objects.unlink(o)
            col.objects.link(o)
    # --- ikan kecil: badan lonjong perak-teal, punggung gelap, garis oranye,
    # ekor+sirip, mata titik; kepala menghadap -Y (searah wajah karakter)
    ikan = empty("ikan_kecil_saluran", None, (-10.25, 3.25, 0.10))
    badan_ikan = mat_noise("AM_IkanPerak", (0.62,0.74,0.72), (0.45,0.62,0.60), 6.0)
    sphere("ikan_badan", ikan, (0,0,0), (0.075,0.21,0.085), badan_ikan, 24)
    sphere("ikan_punggung", ikan, (0,0.01,0.045), (0.062,0.18,0.05),
           mat("AM_IkanPunggung",(0.16,0.34,0.36),0.5), 24)
    box("ikan_garis_oranye", ikan, (0,-0.01,0.005), (0.155,0.30,0.035),
        mat("AM_IkanOranye",(0.95,0.55,0.15),0.5))
    cone("ikan_ekor", ikan, (0,0.27,0.01), 0.11, 0.01, 0.16,
         mat("AM_IkanSirip",(0.95,0.62,0.25),0.6), rot=(math.pi/2,0,0), scale=(1,0.25,1))
    cone("ikan_sirip_atas", ikan, (0,0.03,0.11), 0.07, 0.01, 0.09,
         mat("AM_IkanSirip",(0.95,0.62,0.25),0.6), scale=(0.25,1,1))
    for sx in (-1,1):
        sphere("ikan_mata", ikan, (0.062*sx,-0.15,0.03), (0.018,0.018,0.018), BLACK, 10)
        cone("ikan_sirip_samping", ikan, (0.09*sx,-0.03,-0.02), 0.05, 0.01, 0.09,
             mat("AM_IkanSirip",(0.95,0.62,0.25),0.6),
             rot=(0,math.radians(70*sx),0), scale=(1,0.3,1))
    ke_koleksi(ikan)
    # --- riak melingkar di permukaan air saluran
    riak = empty("riak_saluran", None, (-10.25, 3.25, 0.075))
    m_riak = mat("AM_RiakAir",(0.92,0.97,0.95),0.25)
    bs = [n for n in m_riak.node_tree.nodes if n.type=='BSDF_PRINCIPLED'][0]
    bs.inputs["Emission Color"].default_value=(1,1,1,1)
    bs.inputs["Emission Strength"].default_value=0.35
    for i,r in enumerate((0.24,0.42,0.64)):
        pts = [(r*math.cos(a), r*math.sin(a), 0)
               for a in [j*math.tau/24 for j in range(24)]]
        o = curve("riak_cincin", riak, pts, 0.014, m_riak)
        o.data.splines[0].use_cyclic_u = True
        o.scale = (1,1,0.35)
    ke_koleksi(riak)
    # --- burung sore lewat di atas sawah (sayap V sederhana)
    burung = empty("burung_sore_sawah", None, (-19.0, 12.0, 7.5))
    for i,(dx,dy,dz,s) in enumerate(((0,0,0,1.0),(1.1,-0.7,0.35,0.8),(-1.0,-0.8,0.25,0.85))):
        b = empty("burung", burung, (dx,dy,dz))
        sphere("burung_badan", b, (0,0,0), (0.09*s,0.22*s,0.08*s), BLACK, 14)
        for sx in (-1,1):
            box("burung_sayap", b, (0.30*s*sx,0,0.10*s), (0.55*s,0.16*s,0.02),
                BLACK, rot=(0,math.radians(-28*sx),math.radians(8*sx)))
    ke_koleksi(burung)
    # --- kunang-kunang senja di tepi pematang/saluran
    kunang = empty("kunang_senja_sawah", None, (-11.0, 4.0, 0))
    m_kunang = mat("AM_Kunang",(1.0,0.85,0.35),0.3)
    bs = [n for n in m_kunang.node_tree.nodes if n.type=='BSDF_PRINCIPLED'][0]
    bs.inputs["Emission Color"].default_value=(1.0,0.8,0.3,1)
    bs.inputs["Emission Strength"].default_value=2.2
    import random
    rng = random.Random(7)
    for i in range(14):
        sphere("kunang", kunang,
               (rng.uniform(-1.6,1.8), rng.uniform(-2.6,2.8), rng.uniform(0.35,1.5)),
               (0.025,0.025,0.025), m_kunang, 8)
    ke_koleksi(kunang)
    return ikan

def perbaiki_genangan_sawah():
    """Genangan sawah LEBIH RENDAH dari rumput dan tanah (perintah
    Yang Mulia 19 Des 19:32 WIB). Sebelumnya bidang air_sawah
    z 0,066..0,095 melayang di atas tanah_desa/rumput z 0 dan lumpur
    tanah_sawah maks 0,035, tepinya terbaca pelat air menutupi tanah.
    Petak dibuat CEKUNG: lumpur turun 0,14 (z -0,135..-0,105),
    permukaan air rata z -0,07 (7 cm di bawah tanah/rumput sekitar
    z 0, di atas lumpur), padi turun 0,10 agar pangkal tetap di
    lumpur/air, kaki pematang diperpanjang ke lumpur (puncak tetap
    0,16), tanah_desa dilubangi di area petak, dan keliling petak
    diberi lereng tanah dari permukaan tanah z 0,01 turun ke lumpur.
    Idempoten: penanda objek tepi_petak_sawah_timur."""
    if bpy.data.objects.get("tepi_petak_sawah_timur"):
        return False
    air = bpy.data.objects.get("air_sawah")
    lumpur = bpy.data.objects.get("tanah_sawah")
    if not air or not lumpur:
        return False
    for v in lumpur.data.vertices:
        v.co.z -= 0.14
    for v in air.data.vertices:
        v.co.z = -0.07 - air.location.z
    n_padi = 0
    for o in bpy.data.objects:
        if o.type == 'MESH' and o.name.startswith("padi") and \
                -38 < o.location.x < -13 and -25 < o.location.y < 30:
            o.location.z -= 0.10; n_padi += 1
    for o in bpy.data.objects:
        if o.type == 'MESH' and o.name.startswith("pematang_sawah"):
            for v in o.data.vertices:
                if (o.matrix_world @ v.co).z < 0:
                    v.co.z = -0.15 - o.location.z
    # lubangi tanah_desa (rumput z 0) di area petak agar cekungan terlihat
    tanah = bpy.data.objects.get("tanah_desa")
    if tanah and tanah.type == 'MESH':
        bpy.ops.mesh.primitive_cube_add(location=(-25.5, 2.5, 0))
        cutter = bpy.context.object
        cutter.name = "pemotong_petak_sawah"
        cutter.dimensions = (25.0, 55.0, 0.4)
        bpy.ops.object.transform_apply(location=False, rotation=False,
                                       scale=True)
        mod = tanah.modifiers.new("lubang_petak_sawah", 'BOOLEAN')
        mod.operation = 'DIFFERENCE'; mod.object = cutter
        try:
            mod.solver = 'EXACT'
        except Exception:
            pass
        bpy.context.view_layer.objects.active = tanah
        bpy.ops.object.modifier_apply(modifier=mod.name)
        bpy.data.objects.remove(cutter, do_unlink=True)
    # lereng tanah keliling petak: tepi luar z 0,01 (permukaan tanah/
    # rumput) turun ke lumpur z -0,115 selebar 0,9 m
    m_tepi = None
    pem = bpy.data.objects.get("pematang_sawah")
    if pem and pem.data.materials:
        m_tepi = pem.data.materials[0]
    def lereng(nama, luar, dalam):
        # luar/dalam: daftar titik (x,y) berpasangan sepanjang sisi
        verts, faces = [], []
        for (lx, ly), (dx, dy) in zip(luar, dalam):
            verts.append((lx, ly, 0.01)); verts.append((dx, dy, -0.115))
        for i in range(len(luar) - 1):
            a = 2 * i
            faces.append((a, a + 2, a + 3, a + 1))
        me = bpy.data.meshes.new(nama + "_mesh")
        me.from_pydata(verts, [], faces); me.update()
        o = bpy.data.objects.new(nama, me)
        bpy.context.collection.objects.link(o)
        if m_tepi:
            o.data.materials.append(m_tepi)
        return o
    ys = [-25 + 5.5 * i for i in range(11)]
    xs = [-38 + 2.5 * i for i in range(11)]
    lereng("tepi_petak_sawah_timur",
           [(-13.0, y) for y in ys], [(-13.9, y) for y in ys])
    lereng("tepi_petak_sawah_barat",
           [(-38.0, y) for y in ys], [(-37.1, y) for y in ys])
    lereng("tepi_petak_sawah_utara",
           [(x, 30.0) for x in xs], [(x, 29.1) for x in xs])
    lereng("tepi_petak_sawah_selatan",
           [(x, -25.0) for x in xs], [(x, -24.1) for x in xs])
    print("GENANGAN_SAWAH_DIPERBAIKI air z -0,07 lumpur -0,135..-0,105 "
          f"padi_turun {n_padi} pematang_puncak 0,16 tanah_rumput 0",
          flush=True)
    return True

def perbaiki_kolam_mata_air():
    """Permukaan kolam mata air di bawah tanah pinggiran (perintah
    pengguna 20 Des 2026: tanah pinggiran lebih tinggi dari genangan).
    Sebelumnya kolam_mata_air z 0,05..0,07 melayang di atas tanah_desa
    z 0. Diturunkan rata ke z -0,03 (3 cm di bawah tanah/rumput).
    Idempoten: permukaan sudah <= 0 berarti sudah diperbaiki."""
    kolam = bpy.data.objects.get("kolam_mata_air")
    if not kolam or kolam.type != 'MESH':
        return False
    zs = [(kolam.matrix_world @ v.co).z for v in kolam.data.vertices]
    if max(zs) <= 0.0:
        return False
    for v in kolam.data.vertices:
        v.co.z = -0.03 - kolam.location.z
    print("KOLAM_MATA_AIR_DIPERBAIKI permukaan z -0,03 tanah 0", flush=True)
    return True

# ---------- perbaikan nyata sawit (Yang Mulia 20 Des 2026 09:17-09:21) ----------
# Semak daun asli berlapis (bukan bola hijau), gerobak besi roda
# berjari-jari berputar sebanding laju + tumpukan tandan TBS asli,
# pinggiran parit berliku landai. Dipakai animasi sawit + permanen
# desa tetap gaya Asal Mula. Batang sawit kokoh: animasi hanya
# menggoyang pelepah berdaun, batang/TBS tidak ikut (lihat animasi.py).
import random as _random
from mathutils import Quaternion as _Quaternion

def _mat_nyata(name, srgb, rough=0.8, metal=0.0):
    m = mat(name, srgb, rough)
    bsdf = [n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED'][0]
    bsdf.inputs["Metallic"].default_value = metal
    return m

def _mesh_obj(name, verts, faces, mats, mat_idx=None, parent=None,
              loc=(0, 0, 0), smooth=False):
    me = bpy.data.meshes.new(name + "_mesh")
    me.from_pydata(verts, [], faces); me.update()
    for m in mats:
        me.materials.append(m)
    if mat_idx:
        for pol, mi in zip(me.polygons, mat_idx):
            pol.material_index = mi
    if smooth:
        for pol in me.polygons:
            pol.use_smooth = True
    o = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(o)
    o.location = loc
    if parent:
        o.parent = parent
    return o

def buat_semak_nyata(name, loc, radius=0.55, tinggi=0.75, seed=1,
                     daun=240, parent=None):
    """Rumpun semak seperti nyata: ranting bercabang dari pangkal +
    ratusan daun oval meruncing berlipat tulang tengah, berlapis
    (dalam gelap, luar muda kekuningan), ukuran/arah bervariasi.
    Bukan bola hijau. Origin di pangkal tanah, daun tidak di bawah
    tanah. Mengembalikan root Empty (daun+rantiing anaknya)."""
    rng = _random.Random(seed)
    root = bpy.data.objects.new(name, None)
    bpy.context.scene.collection.objects.link(root)
    root.location = loc
    if parent:
        root.parent = parent
        root.location = loc
    m_gelap = _mat_nyata("AM_SemakDaunGelap", (0.10, 0.30, 0.10), 0.9)
    m_tengah = _mat_nyata("AM_SemakDaunTengah", (0.18, 0.48, 0.16), 0.85)
    m_muda = _mat_nyata("AM_SemakDaunMuda", (0.45, 0.68, 0.22), 0.8)
    m_ranting = _mat_nyata("AM_SemakRanting", (0.32, 0.22, 0.13), 0.95)
    # ranting: tabung meruncing 5 sisi dari pangkal menyebar ke atas
    verts, faces = [], []
    ujung_ranting = []
    for b in range(max(5, int(radius * 14))):
        ang = rng.uniform(0, math.tau)
        miring = rng.uniform(0.15, 0.75) * radius
        atas = Vector((math.cos(ang) * miring, math.sin(ang) * miring,
                       tinggi * rng.uniform(0.55, 0.95)))
        tengah = atas * 0.5 + Vector((rng.uniform(-0.05, 0.05),
                                      rng.uniform(-0.05, 0.05), 0))
        ujung_ranting.append(atas)
        titik = [Vector((0, 0, -0.02)), tengah, atas]
        r0 = 0.020 * (radius / 0.55) ** 0.5
        for si, p in enumerate(titik):
            r = r0 * (1.0 - 0.45 * si / (len(titik) - 1))
            for k in range(5):
                a = k * math.tau / 5 + b
                verts.append(tuple(p + Vector((r * math.cos(a),
                                               r * math.sin(a), 0))))
        base = b * 15
        for si in range(2):
            for k in range(5):
                k2 = (k + 1) % 5
                faces.append((base + si * 5 + k, base + si * 5 + k2,
                              base + (si + 1) * 5 + k2, base + (si + 1) * 5 + k))
    _mesh_obj(name + "_ranting", verts, faces, [m_ranting], parent=root)
    # daun: oval meruncing 7 titik, tulang tengah terangkat (lipatan V)
    verts, faces, midx = [], [], []
    for i in range(daun):
        # posisi di kulit ellipsoid berlapis, rapat di luar
        lapis = rng.random() ** 0.55
        ang = rng.uniform(0, math.tau)
        elev = rng.uniform(-0.15, 1.25)          # condong ke atas
        rr = radius * (0.35 + 0.65 * lapis)
        pusat = Vector((rr * math.cos(ang) * math.cos(elev * 0.55),
                        rr * math.sin(ang) * math.cos(elev * 0.55),
                        tinggi * (0.30 + 0.62 * lapis) *
                        (0.55 + 0.45 * math.sin(elev))))
        if ujung_ranting and rng.random() < 0.45:
            pusat = pusat.lerp(rng.choice(ujung_ranting), 0.45)
        arah = Vector((math.cos(ang) * rng.uniform(0.5, 1.0),
                       math.sin(ang) * rng.uniform(0.5, 1.0),
                       rng.uniform(0.25, 0.95))).normalized()
        L = rng.uniform(0.10, 0.19) * (radius / 0.55) ** 0.35
        W = L * rng.uniform(0.34, 0.46)
        q = Vector((0, 1, 0)).rotation_difference(arah)
        q = q @ _Quaternion((0, 1, 0), rng.uniform(0, math.tau))
        lipat = W * 0.38
        lokal = [(0, 0, 0), (-W / 2, L * 0.32, -lipat * 0.4),
                 (0, L * 0.38, lipat * 0.55), (W / 2, L * 0.32, -lipat * 0.4),
                 (-W * 0.34, L * 0.72, -lipat * 0.25),
                 (0, L * 0.78, lipat * 0.4), (W * 0.34, L * 0.72, -lipat * 0.25),
                 (0, L, 0)]
        base = len(verts)
        for p in lokal:
            v = pusat + q @ Vector(p)
            v.z = max(0.015, v.z)
            verts.append(tuple(v))
        for f in ((0, 1, 2), (0, 2, 3), (1, 4, 5), (1, 5, 2),
                  (2, 5, 6), (2, 6, 3), (4, 7, 5), (5, 7, 6)):
            faces.append(tuple(base + j for j in f))
            midx.append(0 if lapis < 0.38 else (1 if lapis < 0.78 else 2))
    daun_obj = _mesh_obj(name + "_daun", verts, faces,
                         [m_gelap, m_tengah, m_muda], midx, parent=root)
    daun_obj.data.materials[0].use_backface_culling = False
    return root

def _silinder_antara(name, a, b, r, material, parent, sisi=10):
    a, b = Vector(a), Vector(b)
    arah = b - a; panjang = arah.length
    bpy.ops.mesh.primitive_cylinder_add(
        vertices=sisi, radius=r, depth=panjang,
        location=tuple((a + b) / 2))
    o = bpy.context.object; o.name = name
    o.rotation_euler = arah.normalized().to_track_quat('Z', 'Y').to_euler()
    o.data.materials.append(material)
    if parent:
        o.parent = parent
        o.location = tuple((a + b) / 2)
        o.rotation_euler = arah.normalized().to_track_quat('Z', 'Y').to_euler()
    return o

def buat_gerobak_nyata(name="gerobak_besi", loc=(0, 0, 0), tandan_sumber=None):
    """Gerobak besi angkong seperti nyata: bak pelat berusuk + bibir
    atas, poros, dua roda ban karet + pelek besi + 8 jari-jari +
    hub (pivot roda di poros, putar sumbu X lokal sebanding jarak),
    gagang dorong dua sisi, kaki penyangga depan. Depan lokal -Y,
    gagang +Y. Muatan: kloning tandan TBS asli bertumpuk berlapis
    (bawah 3, atas 2, tangkai bergantian) tidak menembus bak.
    Mengembalikan (root, [pivot_roda_kiri, pivot_roda_kanan], R_roda)."""
    root = bpy.data.objects.new(name, None)
    bpy.context.scene.collection.objects.link(root)
    root.location = loc
    m_besi = _mat_nyata("AM_BesiGerobakNyata", (0.46, 0.50, 0.54), 0.42, 0.55)
    m_besi_tua = _mat_nyata("AM_BesiTuaGerobak", (0.30, 0.32, 0.34), 0.55, 0.5)
    m_karat = _mat_nyata("AM_KaratGerobakNyata", (0.52, 0.29, 0.14), 0.85, 0.1)
    m_ban = _mat_nyata("AM_BanGerobakNyata", (0.07, 0.07, 0.08), 0.92)
    def kotak(nm, l, s, m, rot=(0, 0, 0)):
        bpy.ops.mesh.primitive_cube_add(location=l)
        o = bpy.context.object; o.name = nm; o.scale = s
        o.rotation_euler = rot; o.data.materials.append(m)
        o.parent = root; o.location = l; o.rotation_euler = rot
        return o
    # bak: lantai, dinding miring keluar, bibir, rusuk tegak
    kotak(name + "_lantai", (0, 0, 0.54), (0.44, 0.64, 0.03), m_besi_tua)
    for sx in (-1, 1):
        kotak(name + "_sisi", (0.45 * sx, 0, 0.74), (0.025, 0.64, 0.21),
              m_besi, (0, math.radians(7 * sx), 0))
        kotak(name + "_bibir", (0.49 * sx, 0, 0.95), (0.035, 0.66, 0.025), m_besi_tua)
        for ry in (-0.42, 0.0, 0.42):
            kotak(name + "_rusuk", (0.475 * sx, ry, 0.74),
                  (0.018, 0.045, 0.20), m_karat, (0, math.radians(7 * sx), 0))
    kotak(name + "_depan", (0, -0.64, 0.74), (0.44, 0.025, 0.21),
          m_besi, (math.radians(-7), 0, 0))
    kotak(name + "_belakang", (0, 0.64, 0.74), (0.44, 0.025, 0.21),
          m_besi, (math.radians(7), 0, 0))
    kotak(name + "_bibir_depan", (0, -0.67, 0.95), (0.46, 0.035, 0.025), m_besi_tua)
    kotak(name + "_bibir_belakang", (0, 0.67, 0.95), (0.46, 0.035, 0.025), m_besi_tua)
    for sx in (-1, 1):   # rangka bawah memanjang
        kotak(name + "_rangka", (0.34 * sx, 0, 0.47), (0.035, 0.66, 0.035), m_besi_tua)
    # poros melintang
    _silinder_antara(name + "_poros", (-0.56, 0.05, 0.345), (0.56, 0.05, 0.345),
                     0.028, m_besi_tua, root)
    R_RODA = 0.345
    pivot_roda = []
    for sx in (-1, 1):
        pivot = bpy.data.objects.new(name + "_roda_pivot", None)
        bpy.context.scene.collection.objects.link(pivot)
        pivot.parent = root
        pivot.location = (0.52 * sx, 0.05, R_RODA)
        pivot_roda.append(pivot)
        # ban karet (torus sumbu X) menyentuh tanah persis z=0
        bpy.ops.mesh.primitive_torus_add(
            major_radius=R_RODA - 0.045, minor_radius=0.045,
            major_segments=28, minor_segments=10, location=(0, 0, 0))
        ban = bpy.context.object; ban.name = name + "_ban"
        ban.rotation_euler = (0, math.radians(90), 0)
        ban.data.materials.append(m_ban)
        ban.parent = pivot; ban.location = (0, 0, 0)
        ban.rotation_euler = (0, math.radians(90), 0)
        # pelek besi cincin dalam
        bpy.ops.mesh.primitive_torus_add(
            major_radius=R_RODA - 0.085, minor_radius=0.020,
            major_segments=28, minor_segments=8, location=(0, 0, 0))
        pelek = bpy.context.object; pelek.name = name + "_pelek"
        pelek.rotation_euler = (0, math.radians(90), 0)
        pelek.data.materials.append(m_karat)
        pelek.parent = pivot; pelek.location = (0, 0, 0)
        pelek.rotation_euler = (0, math.radians(90), 0)
        # 8 jari-jari besi hub -> pelek (putaran terlihat mata)
        for k in range(8):
            a = k * math.tau / 8
            _silinder_antara(
                name + "_jari", (0, 0, 0),
                (0, (R_RODA - 0.085) * math.cos(a),
                 (R_RODA - 0.085) * math.sin(a)),
                0.013, m_besi_tua, pivot, sisi=8)
        # hub + mur poros
        _silinder_antara(name + "_hub", (-0.045, 0, 0), (0.045, 0, 0),
                         0.055, m_karat, pivot)
        _silinder_antara(name + "_mur", (0.05 * sx, 0, 0), (0.085 * sx, 0, 0),
                         0.032, m_besi_tua, pivot, sisi=6)
    # gagang dorong: pipa dari rangka belakang naik ke pegangan
    for sx in (-1, 1):
        _silinder_antara(name + "_gagang", (0.32 * sx, 0.55, 0.50),
                         (0.32 * sx, 1.38, 0.66), 0.024, m_besi, root)
        _silinder_antara(name + "_pegangan", (0.32 * sx, 1.24, 0.645),
                         (0.32 * sx, 1.42, 0.68), 0.030, m_ban, root)
        _silinder_antara(name + "_penopang_gagang", (0.32 * sx, 0.62, 0.52),
                         (0.32 * sx, 1.05, 0.42), 0.016, m_besi_tua, root)
    # kaki penyangga depan (parkir bak rata, roda tetap menyentuh tanah)
    for sx in (-1, 1):
        _silinder_antara(name + "_kaki", (0.34 * sx, -0.52, 0.50),
                         (0.36 * sx, -0.58, 0.02), 0.022, m_besi_tua, root)
        kotak(name + "_tapak", (0.36 * sx, -0.58, 0.015),
              (0.07, 0.09, 0.015), m_besi_tua)
    # muatan tandan TBS asli bertumpuk berlapis rapi
    sumber = tandan_sumber or bpy.data.objects.get("tandan_tbs")
    if sumber is not None:
        susun = [(-0.22, -0.30, 0.76, 0), (0.22, -0.28, 0.76, 180),
                 (0.0, 0.30, 0.76, 12), (-0.20, 0.02, 1.04, 168),
                 (0.21, 0.05, 1.04, -10)]
        for i, (lx, ly, lz, yaw) in enumerate(susun):
            t = sumber.copy()          # mesh+material TBS disepakati
            t.name = name + f"_tandan_{i}"
            bpy.context.scene.collection.objects.link(t)
            t.parent = root
            t.location = (lx, ly, lz)
            t.scale = (0.52, 0.52, 0.52)
            t.rotation_euler = (math.radians(96), 0, math.radians(yaw))
            t.hide_render = False
    return root, pivot_roda, R_RODA

def parit_pusat_x(y):
    """Garis tengah parit sawit berliku landai (tidak lurus):
    simpangan halus +-0,20 m gelombang panjang, tepi mengikuti."""
    return -32.4 + 0.15 * math.sin((y + 38.0) * 0.62) \
        + 0.05 * math.sin((y + 38.0) * 1.45 + 1.3)

def buat_parit_berliku(name="parit_berliku", y0=-38.6, y1=-25.2):
    """Pinggiran parit berliku landai: pita tanah-rumput profil
    landai (bund rumput z~0,10 -> tebing tanah landai -> dasar
    basah) + pita air mengikuti liku, permukaan z 0,035 lebih
    rendah dari bund/tanah. Menggantikan box lurus lama.
    Mengembalikan (root, objek_air)."""
    root = bpy.data.objects.new(name, None)
    bpy.context.scene.collection.objects.link(root)
    m_bund = mat_noise("AM_BundRumputBerliku", (0.24, 0.52, 0.18),
                       (0.38, 0.64, 0.24), scale=2.2)
    m_tebing = mat_noise("AM_TebingTanahBerliku", (0.42, 0.31, 0.18),
                         (0.30, 0.42, 0.20), scale=2.6)
    m_dasar = mat_noise("AM_DasarBasahBerliku", (0.23, 0.18, 0.11),
                        (0.16, 0.22, 0.14), scale=2.6)
    # profil melintang (offset dari pusat, z, indeks material ruas)
    profil = [(-1.18, 0.005), (-0.92, 0.075), (-0.68, 0.105),
              (-0.52, 0.055), (-0.40, 0.005), (-0.30, -0.035),
              (0.30, -0.035), (0.40, 0.005), (0.52, 0.055),
              (0.68, 0.105), (0.92, 0.075), (1.18, 0.005)]
    ruas_mat = [0, 0, 1, 1, 2, 2, 2, 1, 1, 0, 0]
    langkah = 0.35
    n = int((y1 - y0) / langkah) + 1
    verts, faces, midx = [], [], []
    for i in range(n):
        y = y0 + i * langkah
        cx = parit_pusat_x(y)
        lebar = 1.0 + 0.07 * math.sin(y * 0.9 + 0.6)
        for off, z in profil:
            verts.append((cx + off * lebar, y,
                          z + 0.006 * math.sin(y * 2.3 + off * 4.0)))
    np_ = len(profil)
    for i in range(n - 1):
        for j in range(np_ - 1):
            a = i * np_ + j
            faces.append((a, a + 1, a + np_ + 1, a + np_))
            midx.append(ruas_mat[j])
    tanah = _mesh_obj(name + "_tanah", verts, faces,
                      [m_bund, m_tebing, m_dasar], midx, parent=root,
                      smooth=True)
    # air mengikuti liku, lebar berdenyut halus, di bawah bund
    m_air = bpy.data.materials.get("AM_AirParit") or \
        _mat_nyata("AM_AirParit", (0.16, 0.45, 0.44), 0.12)
    verts, faces = [], []
    for i in range(n):
        y = y0 + i * langkah
        cx = parit_pusat_x(y)
        w = 0.40 + 0.035 * math.sin(y * 1.15 + 0.4)
        verts.append((cx - w, y, 0.035))
        verts.append((cx + w, y, 0.035))
    for i in range(n - 1):
        a = i * 2
        faces.append((a, a + 1, a + 3, a + 2))
    air = _mesh_obj(name + "_air", verts, faces, [m_air], parent=root)
    return root, air

# ---------- jaringan listrik desa (tiang + kabel tersambung) ----------
# Perintah pengguna 20 Des 2026 20:50 WIB: "Tambahkan tiang listrik dan
# kabel yang saling terhubung antara tiang dan rumah".
# Menggantikan 5 tiang pendek RM_tiang_listrik lama (5,2 m di x -3,1,
# kabelnya menembus kanopi beringin, tanpa sambungan rumah).
# Jalur utama timur jalan x 2,65 (tiang beton 7,65 m, palang + 3 isolator,
# 3 kabel melengkung landai), cabang timur ke deret rumah kedua + balai,
# cabang barat ke los pasar + pos ronda, kabel sambungan (SR) dari tiang
# terdekat ke tiap rumah/bangunan. Trafo di tiang tengah desa.
# Tiang = collider anti-tembus otomatis (mesh di tanah); kabel curve di
# atas kepala bukan collider (lihat anti_tembus.py KATA_KABEL).

def _kabel_listrik(parent, name, a, b, sag, radius, material):
    """Kabel melengkung landai (parabola) dari a ke b, ujung persis di
    titik sambung. Poly spline rapat + bevel = terbaca halus."""
    a, b = Vector(a), Vector(b)
    n = 17
    pts = []
    for i in range(n):
        t = i / (n - 1)
        p = a.lerp(b, t)
        p.z -= sag * 4 * t * (1 - t)
        pts.append(p)
    cu = bpy.data.curves.new(name, 'CURVE')
    cu.dimensions = '3D'; cu.bevel_depth = radius; cu.bevel_resolution = 2
    cu.resolution_u = 1
    sp = cu.splines.new('POLY'); sp.points.add(n - 1)
    for pt, p in zip(sp.points, pts):
        pt.co = (*p, 1.0)
    o = bpy.data.objects.new(name, cu)
    bpy.context.collection.objects.link(o)
    if parent: o.parent = parent
    cu.materials.append(material)
    return o

def buat_jaringan_listrik():
    """Bangun jaringan listrik tetap desa. Root LISTRIK_desa di (0,0,0),
    semua anak koordinat dunia. Mengembalikan (root, info dict)."""
    beton = mat_noise("AM_BetonTiangListrik", (0.66, 0.66, 0.62),
                      (0.52, 0.52, 0.49), scale=2.5)
    baja = mat("AM_BajaPalangListrik", (0.42, 0.46, 0.50), 0.45)
    isolator = mat("AM_IsolatorListrik", (0.30, 0.16, 0.10), 0.35)
    kabel_m = mat("AM_KabelListrik", (0.03, 0.03, 0.035), 0.55)
    trafo_m = mat_noise("AM_TrafoListrik", (0.38, 0.46, 0.44),
                        (0.28, 0.35, 0.33), scale=2.0)
    meter_m = mat("AM_MeterListrik", (0.85, 0.86, 0.84), 0.5)
    root = empty("LISTRIK_desa", None, (0, 0, 0))

    # (x, y, tinggi, z_kabel, label) — jalur utama timur jalan
    utama = [(2.65, -36.0, 7.65, 7.45, "utama_1"),
             (2.65, -18.0, 7.65, 7.45, "utama_2"),
             (2.65, -2.0, 7.65, 7.45, "utama_3"),
             (2.65, 16.0, 7.65, 7.45, "utama_4"),
             (2.40, 29.0, 7.65, 7.45, "utama_5"),
             (2.65, 40.0, 7.65, 7.45, "utama_6")]
    # cabang timur deret rumah kedua + balai, cabang barat los/pos ronda
    cabang = [(11.2, -25.0, 7.2, 6.90, "cabang_timur_1"),
              (11.2, -5.0, 7.2, 6.90, "cabang_timur_2"),
              (11.2, 15.0, 7.2, 6.90, "cabang_timur_3"),
              (9.9, 23.0, 7.2, 6.90, "cabang_balai"),
              (-3.6, -21.5, 7.2, 6.90, "cabang_barat_1"),
              (-3.6, -11.0, 7.2, 6.90, "cabang_barat_2")]
    tiang = {}
    for x, y, tinggi, z_kabel, label in utama + cabang:
        r = empty("tiang_listrik_" + label, root, (x, y, 0))
        # batang beton menyempit ke atas, tertanam 0,3 m
        cone("batang_tiang_listrik", r, (0, 0, (tinggi - 0.3) / 2),
             0.17, 0.11, tinggi + 0.3, beton)
        # palang atas (crossarm) melintang X + penyangga diagonal
        z_palang = z_kabel - 0.18
        box("palang_tiang_listrik", r, (0, 0, z_palang),
            (1.7, 0.09, 0.11), baja)
        for sx in (-0.62, 0.62):
            _silinder_antara("penyangga_palang_listrik",
                             (0, 0, z_palang - 0.75), (sx, 0, z_palang - 0.04),
                             0.025, baja, r, sisi=8)
        # 3 isolator di palang (jalur utama) / 2 (cabang)
        offsets = (-0.68, 0.0, 0.68) if label.startswith("utama") \
            else (-0.45, 0.45)
        for ox in offsets:
            cyl("isolator_listrik", r, (ox, 0, z_kabel - 0.09),
                0.045, 0.16, isolator)
            cyl("isolator_listrik_piring", r, (ox, 0, z_kabel - 0.13),
                0.075, 0.035, isolator)
        # gelang klem titik sambungan kabel rumah + papan nomor
        cyl("klem_tiang_listrik", r, (0, 0, z_kabel - 0.55),
            0.135, 0.07, baja)
        box("papan_nomor_tiang_listrik", r, (-0.15, 0, 2.25),
            (0.03, 0.20, 0.28), meter_m)
        tiang[label] = (x, y, z_kabel)

    def kabel_antar(label_a, label_b, offsets, sag):
        xa, ya, za = tiang[label_a]; xb, yb, zb = tiang[label_b]
        # offset tegak lurus arah bentang (palang melintang arah kabel)
        dx, dy = xb - xa, yb - ya
        panjang = math.hypot(dx, dy) or 1.0
        px, py = -dy / panjang, dx / panjang
        for ox in offsets:
            _kabel_listrik(root, "kabel_listrik_antar_tiang",
                           (xa + px * ox, ya + py * ox, za),
                           (xb + px * ox, yb + py * ox, zb),
                           sag, 0.017, kabel_m)

    # kabel antar tiang jalur utama: 3 jalur sejajar melengkung landai
    for a, b in zip(utama, utama[1:]):
        jarak = math.hypot(b[0] - a[0], b[1] - a[1])
        kabel_antar(a[4], b[4], (-0.68, 0.0, 0.68), 0.035 * jarak)
    # pengumpan jalur utama -> cabang + antar tiang cabang: 2 jalur
    for a, b in (("utama_2", "cabang_timur_1"),
                 ("utama_3", "cabang_timur_2"),
                 ("utama_4", "cabang_timur_3"),
                 ("cabang_timur_3", "cabang_balai"),
                 ("utama_2", "cabang_barat_1"),
                 ("cabang_barat_1", "cabang_barat_2")):
        xa, ya, _ = tiang[a]; xb, yb, _ = tiang[b]
        jarak = math.hypot(xb - xa, yb - ya)
        kabel_antar(a, b, (-0.45, 0.45), 0.035 * jarak)

    # trafo di tiang tengah desa (utama_3): tangki + sirip + bushing
    tx, ty, _ = tiang["utama_3"]
    tr = empty("trafo_listrik", root, (tx + 0.58, ty, 0))
    cyl("tangki_trafo_listrik", tr, (0, 0, 5.35), 0.42, 1.15, trafo_m)
    cyl("tutup_trafo_listrik", tr, (0, 0, 5.97), 0.45, 0.09, baja)
    for i in range(8):
        ang = i * math.tau / 8
        box("sirip_trafo_listrik", tr,
            (math.cos(ang) * 0.45, math.sin(ang) * 0.45, 5.35),
            (0.05, 0.16, 0.95), trafo_m, rot=(0, 0, ang))
    for bx in (-0.22, 0.0, 0.22):
        cyl("bushing_trafo_listrik", tr, (bx, 0, 6.22),
            0.05, 0.42, isolator)
        _kabel_listrik(root, "kabel_listrik_trafo",
                       (tx + 0.58 + bx, ty, 6.43),
                       (tx + bx * 2.4, ty, 7.45), 0.06, 0.015, kabel_m)
    for bz in (4.85, 5.85):  # braket ke tiang
        box("braket_trafo_listrik", root, (tx + 0.29, ty, bz),
            (0.62, 0.08, 0.08), baja)

    # kabel sambungan tiang -> rumah/bangunan (titik di dinding bawah
    # lisplang + kotak meter). (label tiang, nama bangunan, titik sambung)
    sambungan = [
        ("utama_1", "puskesmas", (3.52, -38.0, 2.60)),
        ("utama_2", "rumah_02", (5.18, -22.0, 2.55)),
        ("utama_2", "rumah_03", (5.18, -12.0, 2.55)),
        ("utama_3", "warung", (5.18, -4.0, 2.05)),
        ("utama_3", "los_01", (5.02, -9.0, 2.35)),
        ("utama_3", "rumah_04", (5.18, 8.0, 2.55)),
        ("utama_4", "rumah_05", (5.18, 18.0, 2.55)),
        ("utama_5", "rumah_06", (5.18, 30.0, 2.55)),
        ("utama_6", "mushola", (6.18, 38.4, 2.25)),
        ("cabang_timur_1", "rumah_10", (13.08, -25.0, 2.55)),
        ("cabang_timur_2", "rumah_11", (13.08, -5.0, 2.55)),
        ("cabang_timur_3", "rumah_12", (13.08, 15.0, 2.55)),
        ("cabang_balai", "balai_desa", (10.86, 28.0, 2.55)),
        ("cabang_barat_1", "pos_ronda", (-4.60, -18.05, 3.05)),
        ("cabang_barat_2", "los_02", (-4.52, -8.60, 2.45)),
    ]
    for label, bangunan, titik in sambungan:
        x, y, z_kabel = tiang[label]
        awal = (x, y, z_kabel - 0.55)
        # rumah/bangunan beratap: kabel berhenti di ujung pipa sambung
        # besi di dinding yang menjulang di atas lisplang (tidak masuk
        # lereng atap); los/pos terbuka langsung ke tiangnya.
        pakai_pipa = bangunan not in ("los_01", "los_02", "pos_ronda")
        akhir = (titik[0], titik[1], titik[2] + 0.95) if pakai_pipa \
            else titik
        jarak = math.hypot(akhir[0] - x, akhir[1] - y)
        _kabel_listrik(root, "kabel_sambungan_" + bangunan, awal, akhir,
                       0.045 * jarak, 0.014, kabel_m)
        if pakai_pipa:
            cyl("pipa_sambungan_" + bangunan, root,
                (titik[0], titik[1], titik[2] + 0.42), 0.03, 1.15, baja)
            cyl("kabel_turun_" + bangunan, root,
                (titik[0] - (0.05 if titik[0] >= x else -0.05),
                 titik[1], titik[2] + 0.42), 0.012, 1.1, kabel_m)
        # kotak meter + isolator dinding di titik sambung
        arah = 1 if titik[0] >= x else -1
        box("meter_listrik_" + bangunan, root,
            (titik[0] + arah * 0.05, titik[1], titik[2] - 0.42),
            (0.10, 0.26, 0.36), meter_m)
        cyl("isolator_dinding_" + bangunan, root,
            (akhir[0] - arah * 0.03, akhir[1], akhir[2]),
            0.04, 0.14, isolator)

    # burung kabel lama duduk lagi di kabel jalur utama baru
    # (kabel tengah x 2,65; lengkung parabola sama dengan _kabel_listrik)
    burung = [o for o in bpy.data.objects
              if o.name.startswith("RM_burung_kabel") and o.parent is None]
    tempat_burung = [(-14.5, 0.0), (-13.8, 0.0), (-8.0, -0.68),
                     (6.0, 0.0), (22.0, 0.68)]
    for i, b in enumerate(burung[:len(tempat_burung)]):
        by, ox = tempat_burung[i]
        for a, bb in zip(utama, utama[1:]):
            if a[1] <= by <= bb[1]:
                t = (by - a[1]) / (bb[1] - a[1])
                jarak = math.hypot(bb[0] - a[0], bb[1] - a[1])
                sag = 0.035 * jarak
                bz = 7.45 - sag * 4 * t * (1 - t)
                bx = a[0] + (bb[0] - a[0]) * t + ox
                b.location = (bx, by, bz + 0.02)
                break

    info = {"tiang": len(utama) + len(cabang),
            "tiang_utama": len(utama), "tiang_cabang": len(cabang),
            "bangunan_tersambung": len(sambungan),
            "daftar_sambungan": [s[1] for s in sambungan],
            "burung_di_kabel": min(len(burung), len(tempat_burung))}
    print("JARINGAN_LISTRIK", info, flush=True)
    return root, info


# ---------- GERAK CEKATAN permanen (Yang Mulia 25 Des 2026 14:23 WIB) ----------
# Disetujui dari tes 10 dtk (referensi FB 1ESkaHTHhR, analisis
# ~/workspace/analisis-referensi/fb-1ESkaHTHhR/ANALISIS-GERAK.md):
# siku 0..-100 searah alami polos tanpa bola (menggantikan kunci
# -22 lama penyebab kaku; tekuk searah+menyambung mulus, bukan
# melarang tekuk), condong pinggang besar + putar bahu + kepala
# lead/follow, easing per aksi antisipasi eksplisit + overshoot
# 5-10% (ease 'back'), pose berantai tanpa pose mati, jalan kerja
# +-2 langkah/dtk + bob, secondary lag 2-3 frame di pemanggil
# (prop/peci/hijab tertinggal). Produksi berikutnya WAJIB pakai
# RangkaianCekatan+terapkan_cekatan; video sudah render/tayang
# TIDAK diubah. Audit BVH hijab pose cekatan wajib 0 tembus.
SIKU_CEKATAN_MIN, SIKU_CEKATAN_MAKS = -100.0, 0.0


def _clamp01(x):
    return max(0.0, min(1.0, x))


def ease_cekatan(nama, x):
    x = _clamp01(x)
    if nama == "linear":
        return x
    if nama == "out":            # cepat di awal, settle di akhir
        return 1 - (1 - x) ** 3
    if nama == "in":             # antisipasi meluncur masuk aksi
        return x * x * x
    if nama == "inout":
        return x * x * (3 - 2 * x)
    if nama == "back":           # overshoot +-8% lalu settle
        s = 1.35
        return 1 + (s + 1) * (x - 1) ** 3 + s * (x - 1) ** 2
    if nama == "back_kecil":     # overshoot +-4%
        s = 0.85
        return 1 + (s + 1) * (x - 1) ** 3 + s * (x - 1) ** 2
    if nama == "halus":          # smootherstep lama (pembanding)
        return x * x * x * (x * (x * 6 - 15) + 10)
    return x


# pose baku berdiri hidup; semua kunci pose menimpa sebagian
POSE_DASAR_CEKATAN = {
    "expr": "senyum",
    "badan_loc": (0.0, 0.0, 0.55),
    "badan_rot": (0.0, 0.0, 0.0),          # pitch, roll, yaw (derajat)
    "badan_scale": (1.0, 1.0, 1.0),
    "kepala_rot": (0.0, 0.0, 0.0),
    "lengan_kiri_rot": (0.0, 13.0, 0.0),
    "lengan_kanan_rot": (0.0, -13.0, 0.0),
    "siku_kiri": -14.0, "siku_kanan": -14.0,
    "kaki_kiri_rot": (0.0, 0.0, 0.0),
    "kaki_kanan_rot": (0.0, 0.0, 0.0),
    "lutut_kiri": 0.0, "lutut_kanan": 0.0,
    "jalan_w": 0.0,        # bobot overlay jalan kerja
    "tawa_w": 0.0,         # bobot overlay tertawa
    "root_pos": (0.0, 0.0), "root_yaw": 0.0,
}


def _campur(a, b, k):
    if isinstance(a, (tuple, list)):
        return tuple(x + (y - x) * k for x, y in zip(a, b))
    return a + (b - a) * k


class RangkaianCekatan:
    """Kunci pose [(t, dict_pose, easing_ke_kunci_ini), ...].

    Pose kunci adalah timpaan atas POSE_DASAR_CEKATAN; antar kunci semua
    nilai numerik diinterpolasi dengan easing segmennya. Kunci
    antisipasi ditulis eksplisit sebagai pose lawan kecil sebelum
    aksi besar; overshoot dari easing 'back'."""

    def __init__(self, kunci):
        self.kunci = []
        for t, pose, easing in kunci:
            penuh = dict(POSE_DASAR_CEKATAN)
            penuh.update(pose)
            self.kunci.append((float(t), penuh, easing))
        self.kunci.sort(key=lambda k: k[0])

    def sample(self, t):
        ks = self.kunci
        if t <= ks[0][0]:
            return dict(ks[0][1])
        if t >= ks[-1][0]:
            return dict(ks[-1][1])
        for i in range(len(ks) - 1):
            t0, p0, _ = ks[i]
            t1, p1, easing = ks[i + 1]
            if t0 <= t < t1:
                k = ease_cekatan(easing, (t - t0) / max(1e-6, t1 - t0))
                hasil = {}
                for kunci in p0:
                    a, b = p0[kunci], p1[kunci]
                    if isinstance(a, str):
                        hasil[kunci] = b if k >= 0.5 else a
                    else:
                        hasil[kunci] = _campur(a, b, k)
                return hasil
        return dict(ks[-1][1])


def terapkan_cekatan(root, p, t, langkah_per_detik=2.0, fase_jalan=0.0):
    """Terapkan pose sample ke rig + overlay jalan/tawa/napas."""
    pose_berdiri(root)
    d = _parts(root)
    set_expr(root, p.get("expr", "senyum"))
    try:
        set_lipsync(root, 0.0)
    except Exception:
        pass

    loc = list(p["badan_loc"])
    rot = list(p["badan_rot"])
    skala = list(p["badan_scale"])
    kepala = list(p["kepala_rot"])
    lk = list(p["lengan_kiri_rot"]); lr = list(p["lengan_kanan_rot"])
    siku_k, siku_r = p["siku_kiri"], p["siku_kanan"]
    kk = list(p["kaki_kiri_rot"]); kr = list(p["kaki_kanan_rot"])
    lut_k, lut_r = p["lutut_kiri"], p["lutut_kanan"]

    # napas mikro: pose terbaca tidak pernah beku
    napas = math.sin(t * 2 * math.pi * 0.28)
    loc[2] += 0.007 * napas
    skala[0] *= 1 + 0.010 * napas
    skala[1] *= 1 + 0.010 * napas
    skala[2] *= 1 - 0.008 * napas

    # overlay jalan kerja +-2 langkah/dtk: kaki bergantian nyata,
    # lutut menekuk saat ayun, lengan berlawanan + siku memompa,
    # badan bob 2x per siklus + roll, kepala mengangguk tertinggal
    w = p.get("jalan_w", 0.0)
    if w > 0.001:
        f = (t + fase_jalan) * langkah_per_detik * math.pi
        s, c = math.sin(f), math.cos(f)
        kk[0] += w * 36 * s
        kr[0] += w * -36 * s
        lut_k += w * 55 * max(0.0, c)
        lut_r += w * 55 * max(0.0, -c)
        lk[0] += w * -34 * s
        lr[0] += w * 34 * s
        # pompa siku mengecil bila siku dasar sudah menekuk dalam
        # (memegang beban): total tidak pernah mentok clamp
        pompa_k = max(0.0, 1 - abs(siku_k) / 90.0)
        pompa_r = max(0.0, 1 - abs(siku_r) / 90.0)
        siku_k += w * pompa_k * (-38 - 26 * max(0.0, -s))
        siku_r += w * pompa_r * (-38 - 26 * max(0.0, s))
        loc[2] += w * (0.030 * abs(c) - 0.012)
        rot[0] += w * 9.0            # condong kerja ke depan
        rot[1] += w * 5.0 * s
        rot[2] += w * 6.0 * s        # bahu berputar ikut langkah
        kepala[0] += w * (-6.0 + 4.5 * math.sin(f - 0.7))
        kepala[1] += w * -5.0 * s

    # overlay tertawa: kepala mendongak bergoyang +-2 Hz, perut
    # squash bergoyang, badan memantul, lengan atas ikut berdenyut
    wt = p.get("tawa_w", 0.0)
    if wt > 0.001:
        g = math.sin(t * 2 * math.pi * 2.4)
        kepala[0] += wt * 6.0 * g
        kepala[1] += wt * 5.0 * math.sin(t * 2 * math.pi * 1.2)
        loc[2] += wt * 0.020 * g * g
        skala[0] += wt * 0.045 * g
        skala[1] += wt * 0.045 * g
        skala[2] -= wt * 0.040 * g
        lk[1] += wt * 9.0 * g
        lr[1] -= wt * 9.0 * g
        siku_k += wt * 8.0 * g
        siku_r -= wt * 8.0 * g

    # amplop hijab cekatan (audit BVH sapu parameter 25 Des):
    # panel dada hanya bersih bila lengan rapat badan
    # (|ry|<=13 atau terangkat tertawa >=100), lengan
    # -40<=rx<=10, siku>=-55, condong pitch<=12, yaw<=4,
    # kepala kompensasi -0,9*pitch (ayun hijab); di luar itu
    # lengan/siku/condong dijepit ke amplop, bentuk hijab
    # disepakati tidak diubah. Non-hijab bebas penuh.
    if any(k.startswith("jilbab") for k in d):
        rot[0] = min(rot[0], 12.0)
        rot[2] = max(-4.0, min(4.0, rot[2]))
        kepala[2] = max(-4.0, min(4.0, kepala[2]))
        kepala[0] -= rot[0] * 0.9  # kompensasi ayun hijab
        kepala[0] = max(-40.0, min(10.0, kepala[0]))
        rot[1] = max(-6.0, min(6.0, rot[1]))
        siku_k = max(siku_k, -55.0); siku_r = max(siku_r, -55.0)
        for lengan, tanda in ((lk, 1), (lr, -1)):
            lengan[0] = max(-40.0, min(10.0, lengan[0]))
            if abs(lengan[1]) < 100.0:
                lengan[1] = tanda * min(abs(lengan[1]), 13.0)
    d["badan"].location = tuple(loc)
    d["badan"].rotation_euler = tuple(math.radians(v) for v in rot)
    d["badan"].scale = tuple(skala)
    d["kepala"].rotation_euler = tuple(math.radians(v) for v in kepala)
    d["lengan_kiri"].rotation_euler = tuple(math.radians(v) for v in lk)
    d["lengan_kanan"].rotation_euler = tuple(math.radians(v) for v in lr)
    d["kaki_kiri"].rotation_euler = tuple(math.radians(v) for v in kk)
    d["kaki_kanan"].rotation_euler = tuple(math.radians(v) for v in kr)
    # siku cekatan: 0..-100 searah alami saja, polos tanpa bola
    for nama, nilai in (("siku_kiri", siku_k), ("siku_kanan", siku_r)):
        if nama in d:
            v = max(SIKU_CEKATAN_MIN, min(SIKU_CEKATAN_MAKS, nilai))
            d[nama].rotation_euler = (math.radians(v), 0, 0)
    for nama, nilai in (("lutut_kiri", lut_k), ("lutut_kanan", lut_r)):
        if nama in d:
            v = max(0.0, min(95.0, nilai))
            d[nama].rotation_euler = (math.radians(v), 0, 0)
    return {
        "siku_kiri": max(SIKU_CEKATAN_MIN, min(0.0, siku_k)),
        "siku_kanan": max(SIKU_CEKATAN_MIN, min(0.0, siku_r)),
        "badan_pitch": rot[0],
    }


def main():
    # hapus penduduk realistis lama dari SALINAN ini saja
    doomed=[o for o in bpy.data.objects
            if o.name.lower().split('_')[0].split('.')[0] in RESIDENTS or o.type=='ARMATURE']
    bpy.data.batch_remove(doomed)
    print("penduduk realistis dihapus dari varian:", len(doomed), flush=True)
    # template pisang (tpl_*) di titik (0,0) tengah jalan: hapus dari varian
    # (daun+jantung nyasar di still 06 ronde 2); pinus di tengah ujung jalan
    # utama digeser keluar koridor agar jalan bersih total
    for o in list(bpy.data.objects):
        if o.name.startswith("tpl_"):
            bpy.data.objects.remove(o, do_unlink=True)
    for nama, x_baru in (("pinus.032", -6.5), ("pinus.033", 6.5)):
        o = bpy.data.objects.get(nama)
        if o: o.location.x = x_baru
    restyle_materials()
    # garis tepi dipersempit 12->9 cm; marka tengah kuning putus-putus
    # dikembalikan (aspal kini hitam, marka wajar) dengan material kusam
    for o in bpy.data.objects:
        if o.name.startswith("garis_tepi"):
            o.scale.x *= 0.75
        elif o.name.startswith("jalan_jembatan_garis_tepi"):
            o.scale.y *= 0.75
        elif o.name.startswith("marka_tengah") or o.name.startswith("jalan_jembatan_marka"):
            o.hide_render = False; o.hide_viewport = False
            for slot in o.material_slots:
                slot.material = P["marka"]
    for o in bpy.data.objects:
        if o.type=='MESH' and 'awning' in o.name.lower():
            for slot in o.material_slots:
                slot.material = P["kuning"] if 'warung' in o.name.lower() else P["merah"]
    # langit biru + cahaya siang hangat seperti referensi
    w = bpy.context.scene.world or bpy.data.worlds.new("World")
    bpy.context.scene.world = w; w.use_nodes=True
    bg = [n for n in w.node_tree.nodes if n.type=='BACKGROUND']
    if bg:
        bg[0].inputs[0].default_value=(0.17,0.42,0.89,1); bg[0].inputs[1].default_value=0.75
    for o in bpy.data.objects:
        if o.type=='LIGHT' and o.data.type=='SUN':
            o.data.energy=3.2; o.data.color=(1.0,0.94,0.84); o.data.angle=math.radians(4)
            o.rotation_euler=Vector((-0.25,0.45,-0.85)).normalized().to_track_quat("-Z","Y").to_euler()
    # --- beringin: daun ASLI desa dikembalikan (perintah pengguna 18 Des
    # "Perbanyak lagi daun beringin seperti pada daun awal, hingga akar yang
    # menjuntai terlihat menempel ke daun"). Geometri awal dipertahankan:
    # beringin.001 = daun lebat (DaunBeringin -> AM_DaunHijau), beringin =
    # gumpalan lapisan dalam (GumpalanDaun -> AM_DaunGelap pengisi celah),
    # beringin.002 batang, beringin.003 akar gantung asli (keduanya cokelat
    # lewat aturan kulit|akar -> batang). Gugus daun buatan ronde lalu yang
    # jarang/menggumpal TIDAK dibuat lagi.
    import random
    rng = random.Random(42)
    canopy = empty("beringin_kanopi_am", None, (-4.0,-2.0,0))
    # akar gantung tambahan: ujung atas masuk jauh ke massa daun (z atas
    # 4,6-5,6 di dalam kanopi z 1,9-7,5) sehingga terlihat MENEMPEL ke daun,
    # ujung bawah menjuntai bebas di atas tanah; di luar koridor aspal
    # (x dunia <= -2,4) dan tidak masuk los pasar (y dunia >= -6,4)
    dibuat = 0
    while dibuat < 26:
        ang = rng.uniform(0, math.tau); rad = rng.uniform(0.8, 4.3)
        x, y = math.cos(ang)*rad, math.sin(ang)*rad*0.92
        if -4.0 + x > -2.4: continue  # jangan menjuntai di atas aspal
        if -2.0 + y < -6.4: continue  # jangan masuk los pasar
        z_atas = rng.uniform(4.6, 5.6); z_bawah = rng.uniform(1.1, 2.3)
        cyl("akar_gantung", canopy, (x, y, (z_atas+z_bawah)/2),
            rng.uniform(0.02, 0.04), z_atas-z_bawah, P["batang"])
        dibuat += 1
    # akar gantung ASLI (beringin.003) ada yang menjuntai di atas aspal
    # (bbox x sampai -0,12): potong helai yang masuk koridor jalan x > -2,4
    akar_asli = bpy.data.objects.get("beringin.003")
    if akar_asli and akar_asli.type == 'MESH':
        import bmesh
        bm = bmesh.new(); bm.from_mesh(akar_asli.data)
        mw = akar_asli.matrix_world
        doomed = [v for v in bm.verts if (mw @ v.co).x > -2.4]
        bmesh.ops.delete(bm, geom=doomed, context='VERTS')
        bm.to_mesh(akar_asli.data); bm.free()
        print("akar asli di atas aspal dipotong vertex:", len(doomed))
    # strip/petak rumput buatan ronde lalu DIHAPUS: rumput asli desa dipakai
    # bangku kayu depan warung (benda mati + bukti pose duduk)
    bench = empty("bangku_warung", None, (3.4,-7.0,0))
    box("bangku_papan", bench, (0,0,0.45), (1.6,0.42,0.07), P["kayu"])
    for sx in (-0.65,0.65):
        box("bangku_kaki", bench, (sx,0,0.21), (0.09,0.36,0.42), P["kayu_gelap"])
    col = bpy.data.collections.new("Penduduk_AsalMula")
    bpy.context.scene.collection.children.link(col)
    for cfg in CHARACTERS:
        root = make_character(cfg)
        for o in [root]+list(root.children_recursive):
            for c in list(o.users_collection): c.objects.unlink(o)
            col.objects.link(o)
    build_aset_sawah()  # ikan kecil saluran + riak + burung + kunang (aset tetap)
    perbaiki_genangan_sawah()  # air sawah di bawah rumput/tanah (19 Des)
    perbaiki_kolam_mata_air()  # kolam di bawah tanah pinggiran (20 Des)
    buat_jaringan_listrik()  # tiang+kabel tersambung rumah (20 Des 20:50)
    # buang material/tekstur lama yang sudah tidak dipakai (file ramping, render cepat)
    for _ in range(3):
        bpy.data.orphans_purge(do_local_ids=True, do_linked_ids=True, do_recursive=True)
    bpy.ops.wm.save_as_mainfile(filepath=OUT)
    print("TERSAVE", OUT)

if __name__ == "__main__":
    main()
