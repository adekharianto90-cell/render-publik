# buat_stills_v6.py — Balap Liar still CHIBI + SCI-FI (1 Jan 2027)
# Perintah pengguna: karakter chibi Tokoh 3D kita (kepala lebih besar,
# badan lebih pendek/gemuk, mata hitam oval mengkilap ala Tokoh 3D);
# dunia preset sci-fi Opuscar (neon cyan/magenta, panel metalik, holo)
# LEBIH CHIBI (sudut membulat/bevel besar, warna jenuh) tetapi
# PROPORSINYA TIDAK BERUBAH (ukuran jalan/ruko/rumah/RS/gerobak sama
# persis v5); semua paten + PBR (Principled: noise/bump/roughness/AO/
# metallic/coat/refraction/emissive) + COLOR GRADING compositor
# (hue-sat + color balance teal-magenta + kurva S + bloom), palette
# Standard tetap. Kendaraan: NMAX QENNAN paten kendaraan hasil Claude
# yang disetujui pengguna (merah asli, QENNAN lengket, knalpot kanan,
# cover radiator stainless) 1 motor 1 warna. Paten lama tetap: teks
# papan di dalam papannya, frame fokus pembicara, wajah tiap karakter
# bercerita sendiri, kegiatan diekspos, tabrakan jelas, tanpa garis
# angin/ekor lampu, dialog formasi V, audit anti-tembus tiap still,
# uap konstan, reaction beat, shot variation, DOF f/4.
import bpy, math, os, random
from mathutils import Vector
BASE = os.path.dirname(os.path.abspath(__file__))
src = open(os.path.join(BASE, 'buat_stills.py')).read()
src = src.split('# ---------- VIDEO 1')[0]
src = src.replace("cu.extrude=0.01", "cu.extrude=0.002")  # teks sablon menyatu

# ===== V6: NMAX PATEN KENDARAAN (hasil Claude disetujui pengguna) =====
# Model satuan cm, depan +Y, knalpot kanan +X. Skala 0,0085 -> panjang
# 2,00 m, tinggi 1,29 m, lebar 0,76 m; putar -90 -> depan +X, knalpot -Y
# (sama konvensi lama). Lantai/lampu PATEN_ bawaan blend tidak dimuat.
src = src.replace(
    "NMAX_GLB = os.path.expanduser('~/workspace/browser_downloads/sess-2489464789/'\n"
    "    'browser-download-20261230T203752.938529614Z-2-nmax_repaint_glossy_v3_foto.glb')",
    "NMAX_GLB = os.path.expanduser('~/workspace/model-motor-upload/claude-nmax/'\n"
    "    'nmax-qennan-paten-kendaraan.glb')")
src = src.replace(
    "NMAX_BLEND=os.path.expanduser('~/workspace/browser_downloads/sess-2489464789/'\n"
    "    'browser-download-20261230T203748.455050158Z-1-nmax_repaint_glossy_v3_foto.blend')",
    "NMAX_BLEND=os.path.expanduser('~/workspace/model-motor-upload/claude-nmax/'\n"
    "    'nmax-qennan-paten-kendaraan.blend')")
# lantai/lampu/rig PATEN_ bawaan blend tidak dimuat; pentil + mur as
# PATEN_ adalah bagian motor (Wheel Detail) tetap dimuat
src = src.replace(
    "o.name.startswith(('Lantai','RigLampu'))",
    "o.name.startswith(('Lantai','RigLampu','PATEN_Lantai','PATEN_Strip',"
    "'PATEN_Rim','PATEN_Key','PATEN_Fill','PATEN_Directional','PATEN_Suspensi'))")
src = src.replace(
    "    root=sendi(nama+'_root',None,loc)\n"
    "    root.rotation_euler=(rad(roll),0,rad(yaw))",
    "    root=sendi(nama+'_root',None,(loc[0],loc[1],loc[2]+0.078))\n"
    "    root.rotation_euler=(rad(roll),0,rad(yaw-90))\n"
    "    root.scale=(0.0085,0.0085,0.0085)")
# warna: hanya material cat Merah_Glossy*; merah Dimas = asli disetujui,
# tidak dicat ulang. 1 motor 1 warna.
src = src.replace(
    "            if m.name.startswith('Cat') or m.name.startswith('Perak'):",
    "            if m.name.startswith('Merah_Glossy') and tuple(warna)!=(0.75,0.02,0.05):")
# part NMAX paten membawa lokasi sendiri (satuan cm); jangan di-reset
# ke origin / dipindah ke z=-50 seperti templat lama, nanti gepeng
src = src.replace("        if _o.parent is None: _o.location=(0,0,-50)\n", "")
src = src.replace(
    "        else:\n            c.parent=None; c.location=(0,0,0)",
    "        else:\n            c.parent=None  # lokasi asli part dipertahankan")
# hemat memori: mesh motor TIDAK diduplikat (linked data), hanya
# material per objek yang disalin agar warna varian tidak menimpa
src = src.replace(
    "            if o.type=='MESH' and o.data:\n"
    "                o.data=o.data.copy()\n"
    "                for i,slot in enumerate(o.material_slots):\n"
    "                    if slot.material:\n"
    "                        slot.material=slot.material.copy()",
    "            if o.type=='MESH' and o.data:\n"
    "                for i,slot in enumerate(o.material_slots):\n"
    "                    if slot.material:\n"
    "                        _m=slot.material.copy()\n"
    "                        slot.link='OBJECT'\n"
    "                        slot.material=_m")
# contact shadow dikompensasi skala root
src = src.replace(
    "    bola(nama+'_bayang_kontak',(1.0,0.30,0.012),\n"
    "         bahan((0.04,0.04,0.04),1.0,20,0.0,ao=False),root,(0,0,0.012))",
    "    bola(nama+'_bayang_kontak',(88.0,27.0,1.2),\n"
    "         bahan((0.04,0.04,0.04),1.0,20,0.0,ao=False),root,(0,0,1.4))")
# duduk di jok NMAX paten: jok depan x=-0,16, pinggul z=0,82 (jok ~0,73),
# tangan ke grip depan, kaki menekuk di sisi dek (chibi, tidak tembus)
src = src.replace("    ox,oy=-0.02,0.0", "    ox,oy=-0.16,0.0")
src = src.replace("    p['kaki']={1:(56,66,0),-1:(56,66,0)}",
                  "    p['kaki']={1:(46,80,0),-1:(46,80,0)}\n"
                  "    for s in (-1,1): k.paha[s].location.x=s*0.27")
src = src.replace("    p['duduk_z']=motor_loc[2]+0.90",
                  "    p['duduk_z']=motor_loc[2]+0.87")
src = src.replace("        p['lengan'][s]=((s*0.34,-0.35,k.torso_h*0.34),(s,0.7,0.3),'kepal')",
                  "        p['lengan'][s]=((s*0.30,-0.50,k.torso_h*0.28),(s,0.7,0.3),'kepal')")

# kulit/baju/rambut mulus ala Tokoh 3D (bump noise kuat = terasa poly)
src = src.replace(
    "exec(compile(src, 'karakter_v2', 'exec'), globals())",
    "src=src.replace(\"kulit = bahan(c['kulit'], 0.55, 60, 0.04)\","
    "\"kulit = bahan(c['kulit'], 0.42, 60, 0.0)\")\n"
    "src=src.replace(\"baju = bahan(baju_rgb, 0.85, 80, 0.15)\","
    "\"baju = bahan(baju_rgb, 0.82, 80, 0.05)\")\n"
    "src=src.replace(\"celana = bahan(c['celana'], 0.85, 90, 0.18)\","
    "\"celana = bahan(c['celana'], 0.85, 90, 0.06)\")\n"
    "src=src.replace(\"rambut = bahan(c['warna_rambut'], 0.8, 35, 0.45)\","
    "\"rambut = bahan(c['warna_rambut'], 0.65, 35, 0.08)\")\n"
    "exec(compile(src, 'karakter_v2', 'exec'), globals())")
# penonton tidak boleh bertumpuk di titik yang sama (anti-tembus)
src = src.replace(
    "    px=cx-5.6+(i%3)*5.6 if sisi<0 else cx-2.4+(i%3)*2.4",
    "    px=cx-7.2+i*2.9")

# ===== V6: KARAKTER CHIBI TOKOH 3D =====
# Kepala lebih besar, badan lebih pendek + gemuk, kulit lebih terang
# seperti preset Tokoh 3D. Tinggi total mirip lama agar framing tetap.
src = src.replace(
    "    return buat_karakter(dict(nama=nm,kulit=(0.90,0.68,0.50),rambut='jabrik',\n"
    "        pakaian='kaos',warna_kaos=(0.12,0.12,0.16),celana=(0.18,0.25,0.55),\n"
    "        ekspresi=ekspresi,tinggi=1.12,gemuk=0.95))",
    "    return buat_karakter(dict(nama=nm,kulit=(0.96,0.76,0.58),rambut='jabrik',\n"
    "        pakaian='kaos',warna_kaos=(0.12,0.12,0.16),celana=(0.18,0.25,0.55),\n"
    "        ekspresi=ekspresi,tinggi=0.96,gemuk=1.22,skala_kepala=1.16))")
src = src.replace(
    "    k=buat_karakter(dict(nama=nm,kulit=(0.95,0.76,0.61),rambut='botak',\n"
    "        pakaian='kaos',warna_kaos=(0.85,0.55,0.15),celana=(0.45,0.25,0.45),\n"
    "        ekspresi=ekspresi,tinggi=1.0,gemuk=1.08))",
    "    k=buat_karakter(dict(nama=nm,kulit=(0.97,0.79,0.64),rambut='botak',\n"
    "        pakaian='kaos',warna_kaos=(0.85,0.55,0.15),celana=(0.45,0.25,0.45),\n"
    "        ekspresi=ekspresi,tinggi=0.86,gemuk=1.26,skala_kepala=1.15))")
src = src.replace(
    "    return buat_karakter(dict(nama=nm,kulit=(0.85,0.62,0.45),rambut='pendek',\n"
    "        warna_rambut=(0.35,0.33,0.32),kumis=True,pakaian='kaos',\n"
    "        warna_kaos=(0.45,0.50,0.42),celana=(0.30,0.26,0.20),\n"
    "        ekspresi=ekspresi,tinggi=1.08,gemuk=1.05))",
    "    return buat_karakter(dict(nama=nm,kulit=(0.93,0.71,0.53),rambut='pendek',\n"
    "        warna_rambut=(0.35,0.33,0.32),kumis=True,pakaian='kaos',\n"
    "        warna_kaos=(0.45,0.50,0.42),celana=(0.30,0.26,0.20),\n"
    "        ekspresi=ekspresi,tinggi=0.92,gemuk=1.24,skala_kepala=1.15))")
src = src.replace(
    "    return buat_karakter(dict(nama=nm,kulit=(0.88,0.66,0.48),rambut='pendek',\n"
    "        pakaian='kaos',warna_kaos=warna,celana=(0.20,0.20,0.25),\n"
    "        ekspresi=ekspresi,tinggi=tinggi,gemuk=0.95))",
    "    return buat_karakter(dict(nama=nm,kulit=(0.95,0.74,0.56),rambut='pendek',\n"
    "        pakaian='kaos',warna_kaos=warna,celana=(0.20,0.20,0.25),\n"
    "        ekspresi=ekspresi,tinggi=tinggi*0.86,gemuk=1.22,skala_kepala=1.16))")

# ===== V6: DUNIA SCI-FI OPUSCAR, LEBIH CHIBI, PROPORSINYA TETAP =====
# Hanya material + bevel yang berubah; semua ukuran/posisi sama v5.
# PBR: bahan() Principled + Procedural Noise/Bump/Roughness/AO; aspal
# basah reflektif (roughness rendah), baja metalik diatur sesudah exec.
_pbr = [
    ("aspal   = bahan((0.13,0.13,0.15),0.95,7,0.45)",
     "aspal   = bahan((0.05,0.06,0.11),0.32,7,0.30)"),
    ("paving  = bahan((0.60,0.55,0.48),0.92,5,0.5)",
     "paving  = bahan((0.38,0.48,0.55),0.55,5,0.35)"),
    ("beton   = bahan((0.78,0.76,0.72),0.8,6,0.4)",
     "beton   = bahan((0.72,0.82,0.88),0.45,6,0.3)"),
    ("beton2  = bahan((0.55,0.53,0.50),0.85,6,0.45)",
     "beton2  = bahan((0.30,0.38,0.48),0.5,6,0.35)"),
    ("dinding = bahan((0.92,0.85,0.70),0.9,6,0.35)",
     "dinding = bahan((0.88,0.82,0.78),0.75,6,0.25)"),
    ("dinding2= bahan((0.75,0.82,0.88),0.9,6,0.35)",
     "dinding2= bahan((0.55,0.75,0.85),0.6,6,0.25)"),
    ("lantai_m= bahan((0.70,0.58,0.44),0.85,8,0.4)",
     "lantai_m= bahan((0.42,0.40,0.48),0.4,8,0.3)"),
    ("lampu_m = bahan((1.0,0.85,0.55),0.4,40,0.0,emisi=3.0,ao=False)",
     "lampu_m = bahan((0.65,0.95,1.0),0.3,40,0.0,emisi=3.2,ao=False)"),
    ("jendela_m=bahan((1.0,0.80,0.45),0.4,40,0.0,emisi=1.6,ao=False)",
     "jendela_m=bahan((0.45,0.90,1.0),0.25,40,0.0,emisi=1.9,ao=False)"),
    ("spanduk_m=bahan((0.90,0.25,0.20),0.85,90,0.2)",
     "spanduk_m=bahan((0.55,0.12,0.65),0.5,90,0.15)"),
    ("teks_m  = bahan((1,1,1),0.6,60,0.05,emisi=0.4,ao=False)",
     "teks_m  = bahan((0.75,0.98,1.0),0.4,60,0.05,emisi=1.1,ao=False)"),
    ("    warna_ruko=[(0.85,0.60,0.40),(0.55,0.70,0.85),(0.90,0.75,0.45),\n"
     "                (0.70,0.55,0.80),(0.60,0.80,0.65),(0.88,0.55,0.50)]",
     "    warna_ruko=[(0.30,0.55,0.75),(0.45,0.35,0.75),(0.25,0.70,0.70),\n"
     "                (0.65,0.40,0.80),(0.30,0.65,0.55),(0.75,0.45,0.65)]"),
]
for _a, _b in _pbr:
    assert _a in src, _a
    src = src.replace(_a, _b)
# sudut membulat chibi: bevel bangunan/prop diperbesar, ukuran tetap
src = src.replace("bevel=0.03", "bevel=0.12").replace("bevel=0.02", "bevel=0.07")
# PATEN TEKS PAPAN: ukuran teks dihitung dari lebar font terukur,
# papan selalu lebih lebar+tinggi dari teksnya (margin >=0,15 m).
# TOKO/WARUNG sebelumnya teks melayang di atas jendela tanpa papan.
src = src.replace(
    "teks('teks_toko','TOKO BERKAH',(cx-3,5.72,3.35),0.55,teks_m)",
    "kotak('papan_toko',(cx-3,5.74,3.35),(4.6,0.08,0.72),spanduk_m)\n"
    "    teks('teks_toko','TOKO BERKAH',(cx-3,5.68,3.35),0.48,teks_m)")
src = src.replace(
    "teks('teks_warung','WARUNG MAKAN',(cx+3,-5.72,3.35),0.55,teks_m,rot=(rad(90),0,rad(180)))",
    "kotak('papan_warung',(cx+3,-5.74,3.35),(4.6,0.08,0.72),spanduk_m)\n"
    "    teks('teks_warung','WARUNG MAKAN',(cx+3,-5.68,3.35),0.44,teks_m,rot=(rad(90),0,rad(180)))")
# GORENGAN: teks 2,24 m > papan 1,9 m -> papan 2,2 m, teks 0,19 (1,77 m)
src = src.replace("kotak('spanduk_gorengan',(0,-0.47,2.35),(1.9,0.04,0.42),spanduk_m,parent=root)",
                  "kotak('spanduk_gorengan',(0,-0.47,2.35),(2.2,0.04,0.42),spanduk_m,parent=root)")
src = src.replace("teks('teks_gorengan','GORENGAN BU SARI',(0,-0.50,2.35),0.24,teks_m,parent=root)",
                  "teks('teks_gorengan','GORENGAN BU SARI',(0,-0.50,2.35),0.19,teks_m,parent=root)")
# RS: teks 2,90 m > papan 2,4 m -> papan 3,3 m, teks 0,26 (2,51 m)
src = src.replace("kotak('papan_rs',(cx+1.8,3.02,2.9),(2.4,0.06,0.55),putih)",
                  "kotak('papan_rs',(cx+1.2,3.02,2.9),(3.3,0.06,0.55),putih)")
src = src.replace("teks('teks_rs','RUANG PERAWATAN',(cx+1.8,2.97,2.9),0.30,",
                  "teks('teks_rs','RUANG PERAWATAN',(cx+1.2,2.97,2.9),0.26,")

# simpan penonton agar wajah pendukung juga bisa diberi cerita sendiri
src = src.replace("chars=[d1,l1]", "chars=[d1,l1]\npenonton_karakter=[]")
src = src.replace("    chars.append(k)\n# starter",
                  "    chars.append(k); penonton_karakter.append(k)\n# starter")
exec(compile(src, 'buat_stills', 'exec'), globals())

OUT3 = os.path.join(BASE, 'stills-v6'); os.makedirs(OUT3, exist_ok=True)

# Subdivision Surfaces paten kendaraan tetap terpasang, tetapi tipe
# Catmull-Clark pada mesh rip NMAX meledakkan memori OpenSubdiv
# (terukur RSS 3,1 GB hanya Bodi_Utama) -> tipe SIMPLE level 1:
# bentuk tidak berubah, mesh lebih rapat, aman render.
for _o in bpy.data.objects:
    for _m in _o.modifiers:
        if _m.type == 'SUBSURF':
            _m.subdivision_type = 'SIMPLE'

# ===== mata Tokoh 3D: hitam oval mengkilap + kilau putih, tanpa sclera
# putih besar (itu yang membuat karakter lama terasa 3D poly) =====
_mata_hitam = bahan((0.03, 0.03, 0.05), 0.12, 40, 0.0, ao=False)
for _o in bpy.data.objects:
    _induk_mata = _o.parent is not None and '_mata' in _o.parent.name
    if _induk_mata and '_putih' in _o.name and _o.type == 'MESH':
        _o.data.materials.clear(); _o.data.materials.append(_mata_hitam)
        _o.scale = (0.82, 1.0, 1.08)  # oval tegak ala Tokoh 3D
    if _induk_mata and '_pupil' in _o.name and _o.type == 'MESH':
        _o.hide_render = _o.hide_viewport = True  # menyatu mata hitam

# ===== PBR metalik: baja/chrome sungguhan (metallic + coat) =====
for _m in bpy.data.materials:
    if not _m.use_nodes:
        continue
    for _n in _m.node_tree.nodes:
        if _n.type == 'BSDF_PRINCIPLED' and _n.inputs['Roughness'].default_value < 0.2 \
                and not _m.name.startswith(('Merah_Glossy', 'QENNAN', 'PATEN_',
                                            'Stainless', 'Decal')):
            if 'Metallic' in _n.inputs:
                _n.inputs['Metallic'].default_value = 0.85

# ===== props sci-fi neon (set dressing, proporsi dunia tidak berubah) ==
def _pbr_mat(nama, rgb, kasar=0.3, metal=0.0, emisi=0.0, alpha=1.0):
    m = bpy.data.materials.new(nama); m.use_nodes = True
    bs = next(n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED')
    bs.inputs['Base Color'].default_value = srgb(rgb)
    bs.inputs['Roughness'].default_value = kasar
    if 'Metallic' in bs.inputs: bs.inputs['Metallic'].default_value = metal
    if 'Coat Weight' in bs.inputs: bs.inputs['Coat Weight'].default_value = 0.7
    if emisi:
        k = 'Emission Color' if 'Emission Color' in bs.inputs else 'Emission'
        bs.inputs[k].default_value = srgb(rgb)
        bs.inputs['Emission Strength'].default_value = emisi
    if alpha < 1.0:
        bs.inputs['Alpha'].default_value = alpha
        try: m.blend_method = 'BLEND'
        except Exception: pass
    return m

NEON_C = _pbr_mat('neon_cyan', (0.15, 0.85, 1.0), 0.25, 0.0, 3.4)
NEON_M = _pbr_mat('neon_magenta', (1.0, 0.25, 0.85), 0.25, 0.0, 3.2)
NEON_K = _pbr_mat('neon_kuning', (1.0, 0.80, 0.20), 0.25, 0.0, 2.8)
HOLO = _pbr_mat('holo_panel', (0.30, 0.85, 1.0), 0.15, 0.0, 1.1, alpha=0.32)
CHROME = _pbr_mat('chrome_scifi', (0.75, 0.82, 0.90), 0.14, 1.0)

def _strip(nama, loc, scale, mat, rot=(0, 0, 0)):
    return kotak(nama, loc, scale, mat, rot=rot, bevel=0.015)

# jalan sci-fi di cx balapan/tantangan/tabrak: garis neon tepi jalan
# (bukan garis angin/ekor lampu), tiang neon ruko, panel holo, ring start
for _cx in (0, 90, 120):
    for _sy, _mat in ((-3.18, NEON_C), (3.18, NEON_M)):
        _strip(f'neon_tepi{_cx}_{_sy}', (_cx, _sy, 0.035), (24, 0.07, 0.05), _mat)
    for _i, _dx in enumerate((-9, -3, 3, 9)):
        for _sisi, _mat in ((-1, NEON_M), (1, NEON_C)):
            _strip(f'neon_tiang{_cx}_{_i}_{_sisi}',
                   (_cx + _dx, _sisi * 5.72, 2.5), (0.09, 0.07, 4.6), _mat)
            _strip(f'neon_atap{_cx}_{_i}_{_sisi}',
                   (_cx + _dx, _sisi * 5.72, 4.85), (5.4, 0.07, 0.09), _mat)
    for _i, _dx in enumerate((-6, 6)):
        _strip(f'holo_panel{_cx}_{_i}', (_cx + _dx, 5.55, 3.9),
               (2.6, 0.04, 1.15), HOLO)
    cahaya(f'neon_cahaya_c{_cx}', 'POINT', (_cx - 4, -3.4, 3.2), 260, (0.25, 0.8, 1.0))
    cahaya(f'neon_cahaya_m{_cx}', 'POINT', (_cx + 4, 3.4, 3.2), 260, (1.0, 0.3, 0.85))
    # key hangat agar kulit chibi tidak abu-abu teal (lighting 3 titik)
    cahaya(f'key_hangat{_cx}', 'POINT', (_cx, -4.2, 3.6), 380, (1.0, 0.82, 0.62))
# ring holo START (torus emissive) di atas spanduk start cx=0
bpy.ops.mesh.primitive_torus_add(major_radius=1.15, minor_radius=0.035,
                                 major_segments=48, minor_segments=10,
                                 location=(-3.6, 0, 3.15),
                                 rotation=(0, rad(90), 0))
_ring = bpy.context.active_object; _ring.name = 'ring_holo_start'
_ring.data.materials.append(NEON_C)
# interior rumah/RS: trim neon dinding + panel holo (ukuran ruangan tetap)
for _cx in (30, 60, 150, 180):
    _strip(f'neon_dinding{_cx}', (_cx, 3.02, 3.45), (10.4, 0.06, 0.07), NEON_C)
    _strip(f'neon_lantai{_cx}', (_cx, 2.95, 0.10), (10.4, 0.06, 0.06), NEON_M)
    _strip(f'holo_dinding{_cx}', (_cx - 4.1, 2.98, 2.45), (1.25, 0.04, 0.85), HOLO)
# gerobak gorengan + teras: trim neon chibi
_strip('neon_gerobak', (210 - 0.4, 0.62, 2.62), (2.3, 0.06, 0.07), NEON_K)
_strip('neon_gerobak2', (210 - 0.4, 0.62, 1.42), (2.05, 0.06, 0.06), NEON_C)
_strip('holo_menu', (210 + 1.55, 0.75, 2.15), (0.95, 0.04, 1.25), HOLO)
_strip('neon_teras', (240, 1.18, 3.06), (8.6, 0.06, 0.07), NEON_C)
for _dx in (-3.6, -1.2, 1.2, 3.6):
    _strip(f'neon_tiang_teras{_dx}', (240 + _dx, 1.42, 1.45), (0.06, 0.06, 2.8), NEON_M)
print('SCIFI_PROPS_SELESAI', flush=True)
# --- verifikasi paten teks papan (terukur, bukan kira-kira) ---
bpy.context.view_layer.update()
for _t,_p in [('teks_toko','papan_toko'),('teks_warung','papan_warung'),
              ('teks_gorengan','spanduk_gorengan'),('teks_rs','papan_rs'),
              ('teks_start','spanduk_start')]:
    _to=[o for o in bpy.data.objects if o.name.startswith(_t)]
    _po=[o for o in bpy.data.objects if o.name.startswith(_p)]
    for _a,_b in zip(_to,_po):
        _td=sorted(_a.dimensions,reverse=True); _pd=sorted(_b.dimensions,reverse=True)
        print(f'PAPAN {_a.name} teks={_td[0]:.2f}x{_td[1]:.2f} papan={_pd[0]:.2f}x{_pd[1]:.2f} '
              f'margin=({(_pd[0]-_td[0])/2:.2f},{(_pd[1]-_td[1])/2:.2f})',flush=True)
        assert _td[0]<_pd[0] and _td[1]<_pd[1], f'TEKS KELUAR PAPAN {_a.name}'

random.seed(3)

# ===== PATEN WAJAH BERCERITA SENDIRI =====
# Bukan satu label ekspresi untuk semua orang. Tiap karakter dicampur dari
# bentuk mulut + alis kiri/kanan tidak simetris + bukaan mata + arah pupil
# + air mata, sesuai perannya pada detik itu. Nilai alis mengikuti konvensi
# karakter_v2: negatif = ujung dalam turun (marah), positif = ujung dalam
# naik (sedih/khawatir).
CERITA_WAJAH = {
    # mulut, alis(-1,+1), naik_alis, mata(x,z), pupil(x,z), air(-1,+1)
    'tegang_fokus':   ({'marah': .68, 'tutup': .32}, (-20, -15), -.010, (1.00, .78), (.018, .010), (0, 0)),
    'sombong_mengejek': ({'senyum': .72, 'marah': .28}, (8, -18), .012, (1.00, .72), (-.030, .006), (0, 0)),
    'serius_starter': ({'buka': .45, 'tutup': .55}, (-12, -8), .006, (1.02, .92), (.010, .018), (0, 0)),
    'sorak_tertawa':  ({'tertawa': .88, 'senyum': .12}, (5, 10), .026, (1.00, .62), (0, .020), (0, 0)),
    'heran':          ({'bulat': .82, 'kaget': .18}, (18, 3), .030, (1.08, 1.12), (-.024, .012), (0, 0)),
    'takut_penonton': ({'kaget': .62, 'menangis': .38}, (22, 16), .024, (1.08, 1.10), (.026, -.010), (0, 0)),
    'senyum_kagum':   ({'senyum': .82, 'buka': .18}, (4, 8), .016, (1.00, .88), (.012, .016), (0, 0)),
    'sorak_buka':     ({'buka': .78, 'senyum': .22}, (7, 12), .028, (1.04, 1.00), (-.014, .018), (0, 0)),
    'kaget_takut':    ({'kaget': .72, 'menangis': .28}, (20, 14), .030, (1.10, 1.16), (.020, .014), (0, 0)),
    'marah_melawan':  ({'marah': .86, 'buka': .14}, (-24, -19), -.012, (1.00, .76), (-.020, .004), (0, 0)),
    'menangis_keras': ({'menangis': 1.0}, (24, 20), .018, (1.00, .72), (0, -.018), (1, 1)),
    'marah_kecewa':   ({'marah': .72, 'menangis': .28}, (-18, -10), .002, (1.00, .80), (.016, -.006), (.45, 0)),
    'takut_ketahuan': ({'kaget': .58, 'menangis': .42}, (24, 17), .028, (1.10, 1.12), (-.034, -.012), (.7, 0)),
    'khawatir':       ({'menangis': .42, 'kaget': .28, 'tutup': .30}, (23, 18), .024, (1.04, 1.02), (.018, -.008), (.55, 0)),
    'tersinggung':    ({'marah': .62, 'senyum': .20, 'tutup': .18}, (-16, -24), -.006, (1.00, .74), (.026, .002), (0, 0)),
    'mengejek':       ({'tertawa': .66, 'senyum': .34}, (10, -14), .018, (1.00, .64), (-.028, .004), (0, 0)),
    'sorak_heran':    ({'buka': .52, 'bulat': .48}, (16, 6), .030, (1.08, 1.10), (.020, .016), (0, 0)),
    'panik_tabrakan': ({'kaget': .82, 'buka': .18}, (25, 19), .034, (1.12, 1.20), (.012, .020), (0, 0)),
    'takut_melihat':  ({'kaget': .48, 'menangis': .52}, (25, 20), .026, (1.08, 1.08), (-.020, -.006), (.65, 0)),
    'kaget_menolong': ({'kaget': .64, 'buka': .36}, (18, 23), .030, (1.10, 1.14), (.024, .010), (0, 0)),
    'kesakitan':      ({'menangis': .78, 'kaget': .22}, (24, 21), .016, (1.00, .66), (0, -.020), (1, .8)),
    'menyesal':       ({'menangis': .72, 'tutup': .28}, (23, 19), .014, (1.00, .70), (-.014, -.022), (.9, .65)),
    'menahan_tangis': ({'menangis': .46, 'tutup': .54}, (20, 15), .010, (1.00, .76), (.010, -.014), (.5, 0)),
    'haru_menyesal':  ({'menangis': .58, 'senyum': .42}, (21, 17), .014, (1.00, .78), (.018, -.010), (.8, .45)),
    'tidur_lelah':    ({'tutup': 1.0}, (3, 6), -.004, (1.00, .10), (0, 0), (0, 0)),
    'serius_kerja':   ({'senyum': .38, 'tutup': .62}, (-5, -2), .002, (1.00, .84), (.008, -.018), (0, 0)),
    'ramah_melayani': ({'senyum': .86, 'buka': .14}, (5, 8), .014, (1.00, .88), (-.016, .004), (0, 0)),
    'antusias_lapar': ({'buka': .52, 'senyum': .48}, (9, 13), .024, (1.06, 1.04), (.014, -.012), (0, 0)),
    'haru_bahagia':   ({'menangis': .44, 'senyum': .56}, (20, 16), .016, (1.00, .80), (-.010, -.006), (.75, .4)),
    'lega_memaafkan': ({'senyum': .76, 'menangis': .24}, (14, 10), .010, (1.00, .82), (.012, -.004), (.35, 0)),
    'ibu_haru':       ({'senyum': .64, 'menangis': .36}, (18, 14), .015, (1.00, .84), (-.014, -.002), (.6, .3)),
}
_dasar_mata = {}
_dasar_air = {}

def wajah(k, cerita, kepala=None):
    mulut, alis, naik, mata, pupil, air = CERITA_WAJAH[cerita]
    atur_mulut(k, mulut)
    k.bobot_mulut = dict(mulut)
    for s, al in k.alis.items():
        al.location = Vector(al["dasar"]) + Vector((0, -naik * .5, naik))
        al.rotation_euler = (0, s * rad(alis[0] if s < 0 else alis[1]), 0)
    for s, m in k.mata.items():
        m.scale = (mata[0], 1.0, mata[1])
        for ob in m.children:
            kunci = id(ob)
            if kunci not in _dasar_mata:
                _dasar_mata[kunci] = ob.location.copy()
            ob.location = _dasar_mata[kunci].copy()
            if 'pupil' in ob.name or 'kilau' in ob.name:
                ob.location.x += pupil[0]
                ob.location.z += pupil[1]
    for s, ob in zip((-1, 1), k.air):
        kunci = id(ob)
        if kunci not in _dasar_air:
            _dasar_air[kunci] = ob.scale.copy()
        v = air[0] if s < 0 else air[1]
        ob.hide_render = ob.hide_viewport = v <= 0
        if v > 0:
            dasar = _dasar_air[kunci]
            ob.scale = (dasar.x * v, dasar.y * v, dasar.z * (0.65 + 0.45 * v))
    if kepala is not None:
        k.kepala.rotation_euler = (rad(kepala[0]), rad(kepala[1]), rad(kepala[2]))
    print('WAJAH', k.cfg['nama'], cerita, flush=True)

def tampilkan(idx, sembunyi_prefix=(), sembunyi_nama=()):
    objs = shots[idx][1]; sembunyi = shots[idx][6]
    for _, o2, _, _, _, _, _ in shots:
        for o in o2:
            o.hide_render = (o not in objs) or (o in sembunyi) or \
                any(o.name.startswith(p) for p in sembunyi_prefix) or o.name in sembunyi_nama
            o.hide_viewport = o.hide_render
    latar(*shots[idx][5])

def render_still(nama, idx, pos, tgt, lens, duduk=None, sembunyi_prefix=(), sembunyi_nama=()):
    tampilkan(idx, sembunyi_prefix, sembunyi_nama)
    # kepala chibi lebih besar: kamera mundur 12% agar tidak terpotong,
    # frame tetap fokus ke karakter yang berbicara (target sama)
    pos = tuple(t + (p - t) * 1.18 for p, t in zip(pos, tgt))
    kamera(pos, tgt, lens)
    cam_data.dof.use_dof = True
    cam_data.dof.focus_distance = (Vector(tgt) - Vector(pos)).length
    cam_data.dof.aperture_fstop = 4.0
    bpy.context.view_layer.update()
    if audit and not os.environ.get('NO_AUDIT'):
        temuan = audit.audit_shot(
            karakter=shots[idx][2], kamera=cam,
            duduk=duduk if duduk is not None else shots[idx][3],
            csv_path=os.path.join(OUT3, f'audit-{nama}.csv'), label=nama)
        print(f'AUDIT {nama}: {len(temuan)} temuan', flush=True)
        for t in temuan[:8]: print('  ', t, flush=True)
    sc.render.filepath = os.path.join(OUT3, nama + '.png')
    if os.environ.get('DEBUG_VISIBLE'):
        print('VISIBLE', [o.name for o in bpy.data.objects if not o.hide_render],
              flush=True)
    bpy.ops.render.render(write_still=True)
    print('DONE', nama, flush=True)

# ---------- props tambahan ----------
# percikan + debu tabrakan (shot 5, cx=120)
cx = 120
percik_m = bahan((1.0, 0.62, 0.10), 0.4, 40, 0.0, emisi=2.6, ao=False)
percikan = []
for i in range(26):
    a = random.uniform(-0.4, 1.15); r = random.uniform(0.12, 0.85)
    o = bola(f'percikan{i}', (0.055, 0.012, 0.012), percik_m, None,
             (cx + 0.55 + r * math.cos(a), -1.12 + random.uniform(-0.14, 0.14),
              0.07 + r * math.sin(a) * 0.55),
             (0, -a, random.uniform(-0.3, 0.3)))
    percikan.append(o)
debu_m = bahan((0.72, 0.68, 0.62), 0.95, 30, 0.0, ao=False)
for n in debu_m.node_tree.nodes:
    if n.type == 'BSDF_PRINCIPLED':
        n.inputs['Alpha'].default_value = 0.12
try: debu_m.blend_method = 'BLEND'
except Exception: pass
debu = []
for i in range(9):
    o = bola(f'debu_tabrak{i}', (0.22, 0.18, 0.13), debu_m, None,
             (cx - 0.5 + i * 0.34, -1.05 + random.uniform(-0.22, 0.22),
              0.22 + random.uniform(0, 0.30)))
    debu.append(o)
shots[4][1].extend(percikan + debu)

# uap wajan asap konstan (shot 8, cx=210; wajan dunia cx+0.15, 1.43)
uap_m = bahan((0.94, 0.96, 1.0), 0.9, 30, 0.0, ao=False)
for n in uap_m.node_tree.nodes:
    if n.type == 'BSDF_PRINCIPLED':
        n.inputs['Alpha'].default_value = 0.26
try: uap_m.blend_method = 'BLEND'
except Exception: pass
uap = []
for i in range(9):
    ph = i / 9
    s = 0.65 + ph * 1.15
    o = bola(f'uap_wajan_v3_{i}', (0.085 * s, 0.085 * s, 0.16 * s), uap_m, None,
             (210.95 + 0.09 * math.sin(ph * 6 + i), 1.05, 1.62 + ph * 0.95))
    uap.append(o)
# uang pembeli + kantong gorengan ibu (shot 8)
uang_beli = [kotak(f'uang_beli{i}', (210 - 1.72, -0.52, 1.02 + i * 0.025),
                   (0.30, 0.15, 0.008), uang_m, rot=(rad(78), 0, rad(16 + i * 14)))
             for i in range(3)]
kantong = kotak('kantong_gorengan', (210 - 1.42, -0.28, 1.02), (0.30, 0.24, 0.38),
                bahan((0.92, 0.90, 0.85), 0.9, 70, 0.15), bevel=0.05)
shots[7][1].extend(uap + uang_beli + [kantong])

# ---------- render settings ----------
sc.render.engine = 'CYCLES'
sc.cycles.samples = int(os.environ.get('SAMPLES', '12'))
sc.cycles.use_denoising = True
sc.cycles.device = 'CPU'
sc.cycles.max_bounces = 4
sc.cycles.use_adaptive_sampling = True
sc.cycles.adaptive_threshold = 0.05
sc.render.resolution_x = 720; sc.render.resolution_y = 1280
sc.render.resolution_percentage = int(os.environ.get('RES_PCT', '100'))
sc.render.image_settings.file_format = 'PNG'
sc.view_settings.view_transform = 'Standard'  # palette Standard paten
sc.view_settings.exposure = 0.22
# Motion Blur paten kendaraan berlaku di video; di still dimatikan
# (menyala = Cycles mengevaluasi deformasi semua mesh, OOM lokal).
sc.render.use_motion_blur = False
sc.render.motion_blur_shutter = 0.5
try: bloom(sc)
except Exception as e: print('BLOOM_GAGAL', e)

# ===== COLOR GRADING: hue-sat jenuh chibi + color balance teal/magenta
# sci-fi + kurva S kontras, disisipkan sesudah bloom sebelum output =====
def color_grading():
    nt = getattr(sc, 'compositing_node_group', None) or sc.node_tree
    keluar = next(n for n in nt.nodes if n.type in ('GROUP_OUTPUT', 'COMPOSITE'))
    tautan = [l for l in nt.links if l.to_node == keluar]
    assert tautan, 'output compositor tidak ditemukan'
    sumber = tautan[0].from_socket
    nt.links.remove(tautan[0])
    hs = nt.nodes.new('CompositorNodeHueSat')
    try:
        hs.inputs['Saturation'].default_value = 1.22
        hs.inputs['Value'].default_value = 1.03
    except (KeyError, TypeError):
        hs.saturation = 1.22  # Blender 4.5
        hs.value = 1.03
    cb = nt.nodes.new('CompositorNodeColorBalance')
    try:
        # Blender 5.3: Lift/Gamma/Gain warna = input indeks 4/6/8
        cb.inputs[4].default_value = (0.96, 1.02, 1.06, 1.0)  # bayangan teal
        cb.inputs[6].default_value = (1.00, 0.99, 1.02, 1.0)
        cb.inputs[8].default_value = (1.05, 0.99, 1.03, 1.0)  # highlight magenta
    except TypeError:
        # Blender 4.5: properti lift/gamma/gain langsung
        cb.correction_method = 'LIFT_GAMMA_GAIN'
        cb.lift = (0.96, 1.02, 1.06)
        cb.gamma = (1.00, 0.99, 1.02)
        cb.gain = (1.05, 0.99, 1.03)
    nt.links.new(sumber, hs.inputs['Image'])
    nt.links.new(hs.outputs['Image'], cb.inputs['Image'])
    try:
        kurva = nt.nodes.new('CompositorNodeCurveRGB')
        c = kurva.mapping.curves[3]
        c.points[0].location = (0.0, 0.02)
        c.points[1].location = (1.0, 0.99)
        kurva.mapping.update()
        nt.links.new(cb.outputs['Image'], kurva.inputs['Image'])
        nt.links.new(kurva.outputs['Image'], keluar.inputs['Image'])
    except Exception as e:
        print('KURVA_GAGAL', e)
        nt.links.new(cb.outputs['Image'], keluar.inputs['Image'])
    print('COLOR_GRADING_TERpasang'.upper(), flush=True)
color_grading()

ONLY = os.environ.get('ONLY', '')
def mau(nama): return (not ONLY) or any(t in nama for t in ONLY.split(','))

# ===== 01 START balapan: dua motor + wajah tegang diekspos =====
if mau('01'):
    wajah(d1, 'tegang_fokus'); wajah(l1, 'sombong_mengejek')
    wajah(st, 'serius_starter')
    for _k, _c in zip(penonton_karakter, ('sorak_tertawa','heran','senyum_kagum','sorak_buka','takut_penonton','kaget_takut')): wajah(_k, _c)
    render_still('01-start-balapan', 0, (2.50, -3.30, 1.25), (-0.80, -0.30, 1.10), 52)

# ===== 02 SALIP di jalan: motor miring, penonton sorak =====
if mau('02'):
    m1.location = (0.85, -1.25, 0); m1.rotation_euler = (rad(-13), 0, rad(7))
    d1.root.location = (0.83, -1.25, d1.root.location.z)
    d1.root.rotation_euler = (rad(-13), 0, rad(97))
    m2.location = (-1.45, 1.25, 0); m2.rotation_euler = (rad(11), 0, rad(-6))
    l1.root.location = (-1.47, 1.25, l1.root.location.z)
    l1.root.rotation_euler = (rad(11), 0, rad(84))
    wajah(d1, 'kaget_takut'); wajah(l1, 'tegang_fokus')
    wajah(st, 'heran')
    for _k, _c in zip(penonton_karakter, ('kaget_takut','sorak_buka','takut_penonton','sorak_tertawa','heran','senyum_kagum')): wajah(_k, _c)
    render_still('02-salip-miring', 0, (3.30, -3.50, 1.15), (-0.10, -0.35, 1.02), 50)

# ===== 03 MELAWAN orang tua: formasi V, wajah semua terbaca =====
if mau('03'):
    cx = 30
    taruh(d2, cx + 1.30, -0.55, 298); pose_nama(d2, 'tunjuk'); wajah(d2, 'marah_melawan')
    taruh(i2, cx - 1.02, -0.25, 58); pose_nama(i2, 'kepala'); wajah(i2, 'menangis_keras')
    taruh(a2, cx - 0.05, 0.55, 38); pose_nama(a2, 'tunjuk'); wajah(a2, 'marah_kecewa')
    render_still('03-melawan-orang-tua', 1, (cx + 0.15, -4.80, 1.82),
                 (cx + 0.15, 0.00, 1.08), 48, sembunyi_prefix=('kursi_',))

# ===== 04 AMBIL UANG laci: tangan+uang+laci terbuka diekspos =====
if mau('04'):
    cx = 60
    taruh(d3, cx - 3.20, 0.95, 24); pose_nama(d3, 'ulur'); wajah(d3, 'takut_ketahuan')
    for i in range(3):
        o = bpy.data.objects[f'uang_curi{i}']
        o.location = (cx - 2.98, 0.42, 0.94 + i * 0.025); o.scale = (1.55, 1.55, 1)
        o.rotation_euler = (rad(78), 0, rad(14 + i * 16))
    taruh(i3, cx - 1.25, 0.35, 292); pose_nama(i3, 'kepala'); wajah(i3, 'menangis_keras')
    taruh(a3, cx - 2.05, 1.95, 315); pose_nama(a3, 'ulur'); wajah(a3, 'khawatir')
    render_still('04-ambil-uang-laci', 2, (cx - 2.10, -4.10, 1.72),
                 (cx - 2.45, 0.70, 1.05), 50, sembunyi_prefix=('kursi_',))

# ===== 05 TANTANGAN taruhan: uang di tangan teman diekspos =====
if mau('05'):
    cx = 90
    wajah(d4, 'tersinggung')
    taruh(t4, cx + 1.40, 0.30, 322); pose_nama(t4, 'ulur'); wajah(t4, 'mengejek')
    for i in range(4):
        o = bpy.data.objects[f'uang_taruhan{i}']
        o.location = (cx + 0.92, -0.28, 1.00 + i * 0.025); o.scale = (1.45, 1.45, 1)
        o.rotation_euler = (rad(78), 0, rad(30 + i * 12))
    taruh(t4b, cx - 1.75, 1.85, 30); pose_nama(t4b, 'angkat2'); wajah(t4b, 'sorak_heran')
    render_still('05-tantangan-taruhan', 3, (cx + 3.00, -3.20, 1.45),
                 (cx + 0.55, 0.00, 1.02), 52)

# ===== 06 NGEBUT tikungan: motor miring, mobil lawan arah =====
if mau('06'):
    cx = 120
    m5.location = (cx - 0.75, -0.85, 0); m5.rotation_euler = (rad(-24), 0, rad(14))
    naik_motor(d5, (cx - 0.75, -0.85, 0), yaw=14, bungkuk=38)
    d5.root.rotation_euler = (rad(-24), 0, rad(104))
    wajah(d5, 'kaget_takut')
    bpy.data.objects['mobil_root'].location = (cx + 3.05, 1.95, 0)
    taruh(t5, cx - 2.7, 2.35, 35); pose_nama(t5, 'angkat2'); wajah(t5, 'sorak_tertawa')
    taruh(t5b, cx - 1.35, 2.65, 325); pose_nama(t5b, 'angkat2'); wajah(t5b, 'takut_penonton')
    render_still('06-ngebut-tikungan', 4, (cx + 2.90, -3.30, 1.12),
                 (cx - 0.20, -0.30, 1.00), 50, duduk={'dimas5_root'},
                 sembunyi_nama={o.name for o in percikan + debu})

# ===== 07 SAAT TABRAKAN: kontak aspal, percikan, Dimas terlempar =====
if mau('07'):
    cx = 120
    m5.location = (cx + 0.05, -1.05, 0.16); m5.rotation_euler = (rad(58), 0, rad(38))
    d5.root.location = (cx + 0.45, -0.15, 0.55)
    d5.root.rotation_euler = (rad(-38), 0, rad(28))
    p = pose_berdiri(d5)
    for s in (-1, 1):
        S = d5.bahu[s].location; L = d5.a_atas + d5.a_bawah
        d = Vector((s * 0.75, -0.30, 0.75)).normalized()
        p['lengan'][s] = (S + d * L * 0.95, (s, 0.3, -0.5), 'buka')
    p['kaki'] = {1: (38, 55, 0), -1: (-14, 22, 0)}
    p['kepala'] = (-16, 0, -20)
    terapkan_pose(d5, p); wajah(d5, 'panik_tabrakan')
    helm = bpy.data.objects['helm_lepas']; helm.location = (cx + 2.05, 0.25, 0.62)
    kaca = bpy.data.objects['kaca_helm']; kaca.location = (cx + 2.05, -0.03, 0.65)
    taruh(t5, cx - 2.95, 1.55, 305); pose_nama(t5, 'kepala'); wajah(t5, 'takut_melihat')
    taruh(t5b, cx + 0.45, 2.45, 330); pose_nama(t5b, 'ulur'); wajah(t5b, 'kaget_menolong')
    render_still('07-saat-tabrakan', 4, (cx + 3.10, -3.40, 1.30),
                 (cx + 0.35, -0.10, 0.90), 54, duduk={'dimas5_root'})

# ===== 08 SESUDAH tabrakan: terbaring, teman berlari menolong =====
if mau('08'):
    cx = 120
    m5.location = (cx - 0.35, -1.05, 0.30); m5.rotation_euler = (rad(72), 0, rad(30))
    d5.root.location = (cx + 1.20, 0.35, 0.30)
    d5.root.rotation_euler = (rad(-88), 0, rad(118))
    p = pose_berdiri(d5)
    for s in (-1, 1):
        p['lengan'][s] = ((s * 0.62, -0.15, d5.torso_h * 0.85), (s, 0.4, 0), 'buka')
    p['kaki'] = {1: (18, 32, 0), -1: (-8, 14, 0)}
    terapkan_pose(d5, p); wajah(d5, 'kesakitan')
    helm = bpy.data.objects['helm_lepas']; helm.location = (cx + 1.95, -0.35, 0.27)
    kaca = bpy.data.objects['kaca_helm']; kaca.location = (cx + 1.95, -0.63, 0.30)
    taruh(t5, cx - 0.95, 1.65, 318); pose_nama(t5, 'ulur'); wajah(t5, 'khawatir')
    taruh(t5b, cx + 1.35, 2.45, 335); pose_nama(t5b, 'kepala'); wajah(t5b, 'menangis_keras')
    render_still('08-sesudah-tabrakan', 4, (cx + 3.00, -3.20, 1.40),
                 (cx + 0.75, 0.10, 0.65), 52, duduk={'dimas5_root'},
                 sembunyi_nama={o.name for o in percikan})

# ===== 09 RS: gips + ibu pegang tangan, wajah menangis diekspos =====
if mau('09'):
    cx = 150
    wajah(d6, 'menyesal')
    taruh(i6, cx + 0.92, 1.05, 298); pose_nama(i6, 'ulur'); wajah(i6, 'khawatir')
    taruh(a6, cx - 1.95, 1.55, 62); pose_nama(a6, 'ulur'); wajah(a6, 'menahan_tangis')
    render_still('09-rumah-sakit', 5, (cx + 0.50, -4.40, 1.85),
                 (cx + 0.10, 1.20, 1.10), 48)

# ===== 10 AYAH TERTIDUR: Dimas menatap, wajah bercerita =====
if mau('10'):
    cx = 180
    wajah(d7, 'haru_menyesal')
    a7.root.rotation_euler = (0, 0, rad(300))
    wajah(a7, 'tidur_lelah')
    render_still('10-ayah-tertidur', 6, (cx + 1.00, -4.00, 1.72),
                 (cx + 0.85, 1.60, 1.05), 48)

# ===== 11 JUALAN gorengan: Dimas menggoreng, ibu melayani pembeli =====
if mau('11'):
    cx = 210
    taruh(d8, cx + 1.58, 0.55, 318, 0.11); pose_nama(d8, 'kerja'); wajah(d8, 'serius_kerja')
    taruh(i8, cx - 1.05, 0.02, 338, 0.11); pose_nama(i8, 'ulur'); wajah(i8, 'ramah_melayani')
    taruh(p8, cx - 1.88, -1.02, 42, 0.11); pose_nama(p8, 'ulur'); wajah(p8, 'antusias_lapar')
    render_still('11-bantu-gorengan', 7, (cx - 0.55, -5.50, 2.00),
                 (cx - 0.45, 0.55, 1.25), 48)

# ===== 12 PELUK ayah: dekat, ibu haru =====
if mau('12'):
    cx = 240
    taruh(d9, cx - 0.48, 0.30, 35); pose_nama(d9, 'ulur'); wajah(d9, 'haru_bahagia')
    taruh(a9, cx + 0.48, 0.30, 325); pose_nama(a9, 'ulur'); wajah(a9, 'lega_memaafkan')
    taruh(i9, cx + 1.32, -0.48, 320); pose_nama(i9, 'ulur'); wajah(i9, 'ibu_haru')
    render_still('12-peluk-ayah', 8, (cx + 0.00, -4.50, 1.80),
                 (cx + 0.15, 0.30, 1.10), 50,
                 sembunyi_prefix=('pagar',))

print('STILLS_V6_SELESAI')
