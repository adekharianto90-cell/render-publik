#!/usr/bin/env python3
"""Animasi Kota Hantu Episode 5 'Pak Darto Tidak Pernah Meninggalkan
Anaknya' (29 Des 2026). Basis adegan/kamera still ronde 3 (25 adegan,
stasiun+kereta+kondektur Claude terpaten, sepur 1435 pas roda,
kondektur alpha 0,30 skala 0,55, gelang/Bima kecil/Darto muda/
interior gerbong Claude terpaten). Engine animasi di bawah file:
24fps, hard cut, kamera sorot benda disebut narator, lampu berkedip
horor + mati satu-satu, pohon angin sepoi, genangan beriak, kabut
volumetrik tipis (env KABUT>0, untuk GitHub), tas bergerak+ketukan,
tinta manifest merembes, pintu membuka/menutup/membanting, kereta
bergerak akhir roda berputar jarak/radius, dialog mulut bergerak
narasi mulut tutup, gerak cekatan pose-to-pose kontinu posisi/skala
antar shot. Timeline audio final 115,09 dtk di bawah; timeline.json
(produksi: shots/lines audio; paket GH: ramping durasi+dialog
saja tanpa teks VO) mengganti tabel ini bila ada. Mode: -- contoh|full [a b]|qa <dtk..>|audit
Env: FRAMES_OUT RES_X RES_Y SAMPLES THREADS KABUT TIMELINE_JSON."""
import math, os, sys, random, json
import bpy
from mathutils import Vector
# ===== TABEL DURASI FINAL timeline audio (ganti via timeline.json) =====
FPS = 24
TOTAL_DETIK = 115.09         # audio final: 25 adegan, ekor bisikan+ketukan
DURASI = [7.45, 8.24, 2.5, 6.35, 6.39, 3.72, 1.19, 3.17, 5.45, 5.05, 2.91, 2.04, 3.82, 4.48, 4.44, 5.17, 2.1, 3.7, 5.73, 5.19, 1.1, 4.32, 7.92, 2.77, 9.89]
# jendela dialog mulut bergerak (adegan, siapa, mulai, akhir detik
# global timeline audio final); di luar jendela mulut tutup (narasi)
# shot 22 speaker 'Darto' = kondektur visual
DIALOG = [
 (3,'bima',16.79,18.19),
 (4,'bima',24.03,24.54),
 (6,'kondektur',32.23,34.65),
 (7,'bima',35.05,35.84),
 (8,'kondektur',36.54,39.01),
 (11,'anak',50.41,52.42),
 (12,'darto_muda',52.92,54.46),
 (13,'kondektur',55.36,58.28),
 (14,'kondektur',58.68,62.76),
 (17,'kondektur',73.27,74.47),
 (18,'anak',75.67,78.17),
 (21,'bima',89.49,90.19),
 (22,'kondektur',90.79,94.51),
 (24,'bima',103.33,105.20),
 (25,'anak',107.80,110.49)]
BASE = os.path.dirname(os.path.abspath(__file__))
_kandidat = [os.environ.get("TIMELINE_JSON", ""),
             os.path.join(BASE, "timeline.json"),
             os.path.join(BASE, "..", "timeline.json")]
for _cand in _kandidat:
    if _cand and os.path.isfile(_cand):
        _tl = json.load(open(_cand))
        if _tl.get("shots") and len(_tl["shots"]) == 25:
            DURASI = [float(x["dur"]) for x in _tl["shots"]]
            _spk = {"Bima":"bima","kondektur":"kondektur","anak":"anak",
                    "Darto muda":"darto_muda","Darto":"kondektur"}
            _lines = {x["id"]: x for x in _tl.get("lines", [])}
            DIALOG = [(int(sh["shot"]), _spk[_lines[lid]["speaker"]],
                       float(_lines[lid]["start"]),
                       float(_lines[lid]["end"]))
                      for sh in _tl["shots"] for lid in sh.get("lines", [])
                      if lid in _lines
                      and _lines[lid]["speaker"] in _spk]
            print("TIMELINE", _cand, DURASI, flush=True)
        elif _tl.get("durasi") and len(_tl["durasi"]) == 25:
            DURASI = [float(x) for x in _tl["durasi"]]
            if _tl.get("dialog"):
                DIALOG = [(int(a), b, float(c), float(d))
                          for a, b, c, d in _tl["dialog"]]
            print("TIMELINE", _cand, DURASI, flush=True)
        break
MULAI = [sum(DURASI[:i]) for i in range(25)]
TOTAL_FRAME = int(round(sum(DURASI) * FPS))

for p in (BASE, os.path.join(BASE, ".."),
          os.path.join(BASE, "..", "..", "kota-hantu-ep4"),
          os.path.expanduser("~/workspace/desa-tetap"),
          os.path.expanduser("~/workspace/audit-anti-tembus")):
    sys.path.insert(0, os.path.abspath(p))
for p in (BASE, os.path.join(BASE, ".."),
          os.path.join(BASE, "..", "..", "kota-hantu-ep4"),
          os.path.expanduser("~/workspace/desa-tetap"),
          os.path.expanduser("~/workspace/audit-anti-tembus")):
    sys.path.insert(0, os.path.abspath(p))
import gaya_asalmula as G
OUT = os.environ.get("OUTDIR", os.path.join(BASE, "stills-ep5"))
os.makedirs(OUT, exist_ok=True)
scene = bpy.context.scene
scene.render.engine = os.environ.get('ENGINE','CYCLES')
if scene.render.engine=='BLENDER_WORKBENCH':
    scene.display.shading.light='STUDIO'; scene.display.shading.color_type='MATERIAL'
    scene.display.shading.show_cavity=True; scene.display.shading.cavity_type='BOTH'
    scene.display.shading.show_shadows=True
if scene.render.engine=='BLENDER_EEVEE':
    scene.eevee.taa_render_samples=16
scene.cycles.samples = int(os.environ.get("SAMPLES", "16"))
scene.cycles.use_adaptive_sampling = True
scene.cycles.adaptive_threshold = 0.10
scene.cycles.use_light_tree = False
scene.cycles.max_bounces = 3
scene.cycles.transparent_max_bounces = 12
scene.cycles.use_denoising = True
scene.render.resolution_percentage = int(os.environ.get('RESPCT','100'))
scene.render.resolution_x = 720; scene.render.resolution_y = 1280
scene.view_settings.view_transform = 'Standard'  # checklist paten
scene.sequence_editor_clear()
scene.render.use_compositing=False; scene.render.use_sequencer=False
scene.use_nodes=False
random.seed(48)
AKTOR = {"AM_darto", "AM_anak_bima"}
lindung = set()
for o in bpy.data.objects:
    if o.parent is None and o.name in AKTOR:
        lindung.add(o.name); lindung.update(c.name for c in o.children_recursive)
for o in bpy.data.objects:
    if o.name not in lindung: o.hide_render = True
darto = bpy.data.objects["AM_darto"]; bima = bpy.data.objects["AM_anak_bima"]
for o in (darto, bima):
    for x in [o] + list(o.children_recursive):
        if not x.name.startswith("wajah_"): x.hide_render = False

import stasiun_claude as STN
print('TAHAP stasiun',flush=True); STN.buat_stasiun_kota()
for _o in bpy.data.objects:
    if _o.name.startswith('STN_rel_'):
        _o.location.y += 0.184 if _o.name.endswith('_2') else -0.184
print('SEPUR rel digeser keluar 184mm -> 1435 pas roda kereta',flush=True)
import kereta_claude as KRT
print('TAHAP kereta',flush=True); kereta = KRT.buat_kereta(); print('TAHAP kereta ok',flush=True); krt_root = kereta["root"]
# jalur 1 y=-4,6 kepala rel z=0,40; gerbong terakhir di tengah peron
def taruh_kereta(x=14.0, tampil=True, pintu=0.0, lampu=True):
    for o in bpy.data.objects:
        if o.name.startswith("KRT_"): o.hide_render = not tampil
    krt_root.location = (x if tampil else 300.0, -4.6, 0.40); krt_root.rotation_euler = (0,0,0)
    KRT.buka_pintu_gerbong(pintu, sisi='Ki')  # sisi peron +Y
    KRT.nyalakan_lampu(malam=lampu)

# kondektur Claude terpaten (957 baris, GHOST_ALPHA 0,30)
import kondektur_claude as KND
if bpy.context.window: bpy.context.window.scene = scene
kond = KND.ROOT; kond.name = "AM_kondektur"
for _o in list(KND.KOL.objects):
    if _o.parent is None and _o != kond:
        bpy.data.objects.remove(_o, do_unlink=True)
for _o in [kond] + list(kond.children_recursive):
    if _o.name not in scene.collection.objects:
        try: scene.collection.objects.link(_o)
        except Exception: pass
for _o in [kond] + list(kond.children_recursive):
    if _o.type == 'MESH': _o.visible_shadow = False
KND.set_ghost_alpha(0.30)
for _m in KND.MATERIAL.values(): _m.surface_render_method='DITHERED'
scene.cycles.transparent_max_bounces=4; KND.SCENE.cycles.transparent_max_bounces=4
for _nm, _kuat in (("Kepala", 0.30), ("Putih", 0.35), ("Kulit", 0.05)):
    _m = KND.MATERIAL.get(_nm)
    if _m:
        _m.node_tree.nodes["KND_BSDF"].inputs[
            "Emission Strength"].default_value = _kuat
kond.scale = (0.55, 0.55, 0.55)
kond.rotation_mode = 'XYZ'  # ROOT Claude quaternion: rotation_euler
# taruh() terabaikan -> kondektur selalu punggung (bug Ep4 ronde2)  # ronde3: skala proporsional sejajar karakter  # tinggi ~1,78 m sejajar Darto
print('TAHAP kond Claude ok',flush=True)
scene.cycles.samples=int(os.environ.get('SAMPLES','16'))
def tampil_kond(on):
    if not on: kond.location=(300,0,0)
    for x in [kond] + list(kond.children_recursive):
        x.hide_render = not on
tampil_kond(False)

# dunia malam + bulan (Directional Shadow checklist)
w = scene.world; w.use_nodes = True
w.node_tree.nodes.clear()
tc = w.node_tree.nodes.new('ShaderNodeTexCoord')
sep = w.node_tree.nodes.new('ShaderNodeSeparateXYZ')
ramp = w.node_tree.nodes.new('ShaderNodeValToRGB')
ramp.color_ramp.elements[0].position = 0.42
ramp.color_ramp.elements[0].color = (0.05,0.07,0.14,1)
ramp.color_ramp.elements[1].position = 0.72
ramp.color_ramp.elements[1].color = (0.008,0.018,0.07,1)
vol = w.node_tree.nodes.new('ShaderNodeVolumeScatter')
vol.inputs['Color'].default_value=(0.45,0.58,0.80,1); vol.inputs['Density'].default_value=float(os.environ.get('KABUT','0'))
bg = w.node_tree.nodes.new('ShaderNodeBackground'); bg.inputs[1].default_value = 1.35
out = w.node_tree.nodes.new('ShaderNodeOutputWorld')
KABUT_NODE = vol
for a,b in ((tc.outputs["Normal"],sep.inputs[0]),(sep.outputs["Z"],ramp.inputs[0]),
            (ramp.outputs[0],bg.inputs[0]),(bg.outputs[0],out.inputs[0])):
    w.node_tree.links.new(a,b)
if float(os.environ.get('KABUT','0'))>0:
    w.node_tree.links.new(vol.outputs[0],out.inputs[1])
ld = bpy.data.lights.new("KH_bulan",'SUN'); ld.energy=0.95
ld.color=(0.5,0.65,1.0); ld.angle=0.4
bulan = bpy.data.objects.new("KH_bulan",ld)
bulan.rotation_euler = Vector((0.5,-0.4,-0.75)).normalized().to_track_quat("-Z","Y").to_euler()
scene.collection.objects.link(bulan)
def cahaya(nama, loc, energi, warna=(1.0,0.72,0.42)):
    d = bpy.data.lights.new(nama,'POINT'); d.energy=energi; d.color=warna
    d.shadow_soft_size=0.35
    o = bpy.data.objects.new(nama,d); o.location=loc
    scene.collection.objects.link(o); return o
isi = cahaya("KH_isi",(0,-6,4),30,(0.55,0.68,1.0))
def emisi(nama, warna, kuat):
    m = G.mat(nama, warna, 0.5)
    bs=[n for n in m.node_tree.nodes if n.type=='BSDF_PRINCIPLED'][0]
    bs.inputs["Emission Color"].default_value=(*warna,1)
    bs.inputs["Emission Strength"].default_value=kuat
    return m
def tembus(nama, warna, alpha, ek=0.0):
    m=G.mat(nama,warna,0.6)
    bs=[n for n in m.node_tree.nodes if n.type=='BSDF_PRINCIPLED'][0]
    bs.inputs["Alpha"].default_value=alpha
    if ek:
        bs.inputs["Emission Color"].default_value=(*warna,1)
        bs.inputs["Emission Strength"].default_value=ek
    m.surface_render_method='DITHERED'; return m
M={"kertas":G.mat("KH4_kertas",(0.86,0.80,0.64),0.9),
 "tinta":G.mat("KH4_tinta",(0.10,0.09,0.10),0.9),
 "merah_teks":emisi("KH4_merah_teks",(0.85,0.10,0.08),0.35),
 "kayu":G.mat_noise("KH4_kayu",(0.42,0.30,0.18),(0.28,0.19,0.11),3),
 "besi":G.mat("KH4_besi",(0.22,0.23,0.25),0.55),
 "kulit_tas":G.mat_noise("KH4_tas",(0.38,0.24,0.13),(0.24,0.15,0.08),4),
 "kabut":tembus("KH4_kabut",(0.62,0.72,0.88),0.05,0.08),
 "air":tembus("KH4_genangan",(0.20,0.38,0.55),0.55,0.25),
 "daun":G.mat_noise("KH4_daun",(0.10,0.30,0.14),(0.05,0.18,0.08),3),
 "batang":G.mat_noise("KH4_batang",(0.30,0.20,0.12),(0.18,0.12,0.07),4),
 "putih":G.mat("KH4_putih",(0.90,0.88,0.82),0.8),
 "kuning":emisi("KH4_kuning",(1.0,0.80,0.20),0.6),
 "riak":tembus("KH4_riak_mat",(0.75,0.85,0.95),0.35,0.30),
 "berkas":tembus("KH4_berkas",(1.0,0.82,0.45),0.10,0.35),
 "merah":G.mat("KH4_merah",(0.62,0.12,0.10),0.7),
 "lampu":emisi("KH4_lampu",(1.0,0.80,0.45),6.0)}
grup={}
def grup_baru(nama):
    r=G.empty("KH4_"+nama,None,(0,0,0)); grup[nama]=r; return r
def tampil_grup(aktif):
    for nama,r in grup.items():
        for x in [r]+list(r.children_recursive):
            x.hide_render = nama not in aktif
def box(parent,loc,scale,mat,rot=(0,0,0)):
    return G.box("KH4_b",parent,loc,tuple(v*2 for v in scale),mat,rot)
def cyl(parent,loc,r,d,mat,rot=(0,0,0),scale=(1,1,1)):
    return G.cyl("KH4_c",parent,loc,r,d,mat,rot,scale)
def sph(parent,loc,scale,mat):
    return G.sphere("KH4_s",parent,loc,scale,mat,20)
def teks(parent,isi_teks,loc,ukuran,mat,rot=(math.radians(90),0,0),extrude=0.008):
    cu=bpy.data.curves.new("KH4_teks",'FONT'); cu.body=isi_teks
    cu.size=ukuran; cu.align_x='CENTER'; cu.align_y='CENTER'; cu.extrude=extrude
    o=bpy.data.objects.new("KH4_teks",cu); o.location=loc; o.rotation_euler=rot
    scene.collection.objects.link(o)
    if mat: cu.materials.append(mat)
    if parent: o.parent=parent
    return o
PH=0.50
def taruh(root,x,y,deg,z=PH+0.040):
    if root in (anak_claude,siluet_claude,darto_muda) if 'anak_claude' in globals() else False:
        root.rotation_euler=(0,0,math.radians(deg)); root.location=(x,y,z-0.040); return
    if root.name=='AM_kondektur':
        z-=0.021
    # rotation_mode XYZ (pola Ep4): rotation_euler untuk semua root;
    # rotation_quaternion di mode XYZ membuat kondektur membelakangi
    # kamera (terbukti contoh shot 6 vs still ronde 3)
    root.rotation_euler=(0,0,math.radians(deg))
    root.location=(x,y,z)
def tampil_karakter(d=True,b=True):
    for root,on in ((darto,d),(bima,b)):
        for x in [root]+list(root.children_recursive):
            p=x; wajah=False
            while p is not None:
                if p.name.startswith("wajah_"): wajah=True; break
                p=p.parent
            if not wajah or not on: x.hide_render=not on; x.hide_viewport=not on
cam=bpy.data.objects.new("KH4_Kamera",bpy.data.cameras.new("KH4_Kamera"))
scene.collection.objects.link(cam); scene.camera=cam
def bidik(pos,target,lens=30,energi=35):
    cam.location=pos; cam.data.lens=lens
    cam.rotation_euler=(Vector(target)-Vector(pos)).to_track_quat("-Z","Y").to_euler()
    isi.location=((pos[0]+target[0])/2,(pos[1]+target[1])/2,max(pos[2],target[2])+1.6)
    isi.data.energy=energi
def arah(deg):
    a=math.radians(deg); return Vector((math.sin(a),-math.cos(a),0))
def tangan(root,sisi="kanan"):
    bpy.context.view_layer.update(); d=G._parts(root); siku=d["siku_"+sisi]
    for c in siku.children:
        if c.name.startswith("tangan"): return c.matrix_world.translation.copy()
    return siku.matrix_world.translation.copy()
def toleh(root,deg):
    G._parts(root)["kepala"].rotation_euler=(0,0,math.radians(deg))
def pose_pegang(root,expr="kaget"):
    G.gerak_diam_hidup(root,0.4,expr=expr); d=G._parts(root)
    d["lengan_kanan"].rotation_euler=(math.radians(-68),math.radians(-8),math.radians(-6))
    d["siku_kanan"].rotation_euler=(math.radians(-22),0,0)
def pose_dua(root,expr="kaget"):
    G.gerak_diam_hidup(root,0.4,expr=expr); d=G._parts(root)
    d["lengan_kanan"].rotation_euler=(math.radians(-62),math.radians(-20),math.radians(-8))
    d["lengan_kiri"].rotation_euler=(math.radians(-62),math.radians(20),math.radians(8))
    for k in ("siku_kanan","siku_kiri"):
        d[k].rotation_euler=(math.radians(-28),0,0)
def senter(r,root,deg):
    f=arah(deg); hp=tangan(root)
    g=G.empty("KH4_senter",r,tuple(hp+f*0.05)); g.rotation_euler=(0,0,math.radians(deg))
    cyl(g,(0,0.02,0),0.058,0.30,M["merah"],rot=(math.radians(90),0,0)).name="KH4_senter_badan"
    cyl(g,(0,-0.19,0),0.088,0.10,M["besi"],rot=(math.radians(90),0,0))
    sph(g,(0,-0.25,0),(0.072,0.028,0.072),M["lampu"])
    bk=G.cone("KH4_berkas",g,(0,-1.05,-0.10),0.05,0.42,1.6,M["berkas"],rot=(math.radians(96),0,0))
    bk.visible_shadow=False
    c=cahaya("KH4_senter_c",tuple(hp+f*0.7),80); c.parent=r
def papan_tiket(r,loc,deg,skala=1.0,baris=("48 PENUMPANG","JAM 12.00")):
    g=G.empty("KH4_tiket",r,loc); g.rotation_euler=(0,0,math.radians(deg))
    g.scale=(skala,skala,skala)
    box(g,(0,0,0),(0.34,0.015,0.22),M["kertas"]).name="KH4_tiket_kertas"
    teks(g,baris[0],(0,-0.03,0.09),0.085,M["tinta"],extrude=0.002)
    teks(g,baris[1],(0,-0.03,-0.09),0.085,M["merah_teks"],extrude=0.002)
    return g
def pegang_tiket(r,root,deg,skala=1.0,baris=("48 PENUMPANG","JAM 12.00")):
    pose_dua(root); hk,hl=tangan(root),tangan(root,"kiri")
    t=(hk+hl)/2+arah(deg)*0.45; t.z=max(hk.z,hl.z)-0.12
    return papan_tiket(r,tuple(t),deg,skala,baris)
def manifest48(r,loc,deg,skala=1.0,reveal=False):
    g=G.empty("KH4_manifest",r,loc); g.rotation_euler=(0,0,math.radians(deg))
    g.scale=(skala,skala,skala)
    box(g,(0,0,0),(0.40,0.02,0.46),M["kayu"]).name="KH4_manifest_papan"
    box(g,(0,-0.022,0),(0.36,0.008,0.42),M["kertas"])
    if reveal:
        teks(g,"47 PENUMPANG\nDIEVAKUASI", (0,-0.04,0.22),0.085,M["tinta"],extrude=0.002)
        teks(g,"SATU PETUGAS\nTERTINGGAL",(0,-0.04,-0.08),0.085,M["merah_teks"],extrude=0.002)
        teks(g,"30 TAHUN",(0,-0.04,-0.32),0.09,M["merah_teks"],extrude=0.002)
        return g
    teks(g,"MANIFEST 48",(0,-0.04,0.36),0.09,M["tinta"],extrude=0.002)
    for i,no in enumerate((44,45,46,47)):
        z=0.20-i*0.11
        teks(g,"%d. PENUMPANG"%no,(0,-0.04,z),0.075,M["tinta"],extrude=0.002)
        box(g,(0,-0.045,z),(0.28,0.006,0.011),M["merah"],rot=(0,math.radians(5),0))
    teks(g,"48. BIMA",(0,-0.04,-0.30),0.10,M["merah_teks"],extrude=0.002)
    return g
def pegang_manifest(r,root,deg,skala=1.0,reveal=False):
    pose_dua(root); hk,hl=tangan(root),tangan(root,"kiri")
    t=(hk+hl)/2+arah(deg)*0.48; t.z=max(hk.z,hl.z)-0.30
    return manifest48(r,tuple(t),deg,skala,reveal)
def kabut(r,n=8,xr=(-14,14),yr=(-9,-3)):
    return  # kabut volumetrik di animasi; bola transparan membunuh Cycles lokal
    for _ in range(n):
        o=sph(r,(random.uniform(*xr),random.uniform(*yr),random.uniform(0.5,1.6)),
              (random.uniform(1.6,3.0),random.uniform(0.9,1.6),0.28),M["kabut"])
        o.visible_shadow=False
def pohon(r,x,y,skala=1.0):
    g=G.empty("KH4_pohon",r,(x,y,0)); g.scale=(skala,)*3
    cyl(g,(0,0,1.4),0.14,2.8,M["batang"])
    for dx,dy,dz,s in ((0,0,3.4,1.25),(-0.8,0.2,2.9,0.9),(0.8,-0.1,3.0,0.95)):
        sph(g,(dx,dy,dz),(s,s*0.85,s*0.8),M["daun"])
    return g
def genangan(r,x,y):
    o=cyl(r,(x,y,PH+0.006),0.55,0.012,M["air"],scale=(1.5,0.8,1))
    o.visible_shadow=False
    for rr in (0.18,0.32,0.46):  # riak tidak diam (animasi: membesar)
        ring=cyl(r,(x,y,PH+0.014),rr,0.006,M["riak"],scale=(1.5,0.8,1))
        ring.name="KH4_riak"; ring.visible_shadow=False
def lampu_jalan(r,nyala=3):
    for i,lx in enumerate((-13,-9.5,-6)):
        cyl(r,(lx,-10.5,2.1),0.07,4.2,M["besi"])  # tepi jalan, bukan rel
        sph(r,(lx,-10.5,4.3),(0.2,0.2,0.15),M["lampu"] if i<nyala else M["besi"]).name="KH4_bola_lampu_jalan_%d"%i
        if i<nyala:
            c=cahaya("KH4_lj%d"%i,(lx,-10.5,4.0),60); c.parent=r
def tas_tua(r,loc,deg=0,buka=False):
    g=G.empty("KH4_tas",r,loc); g.rotation_euler=(0,0,math.radians(deg))
    box(g,(0,0,0.20),(0.34,0.17,0.20),M["kulit_tas"]).name="KH4_tas_badan"
    box(g,(0,0,0.42),(0.35,0.18,0.035),M["kulit_tas"],
        rot=(math.radians(-55),0,0) if buka else (0,0,0))
    cyl(g,(0,0,0.50),0.035,0.34,M["besi"],rot=(0,math.radians(90),0))
    box(g,(0,-0.175,0.22),(0.10,0.012,0.07),M["besi"])
    return g
def foto(r,loc,deg,skala=1.0):
    g=G.empty("KH4_foto",r,loc); g.rotation_euler=(0,0,math.radians(deg))
    g.scale=(skala,)*3
    box(g,(0,0,0),(0.26,0.012,0.32),M["kertas"]).name="KH4_foto_kertas"
    sph(g,(-0.10,-0.03,0.10),(0.075,0.02,0.085),M["putih"])   # Darto muda
    box(g,(-0.10,-0.03,-0.10),(0.09,0.02,0.12),M["besi"])
    sph(g,(0.11,-0.03,0.02),(0.06,0.02,0.07),M["putih"])      # anak
    box(g,(0.11,-0.03,-0.14),(0.07,0.02,0.09),M["merah"])
    box(g,(0.11,-0.045,0.02),(0.09,0.008,0.016),M["merah"],rot=(0,math.radians(35),0))
    box(g,(0.11,-0.045,0.02),(0.09,0.008,0.016),M["merah"],rot=(0,math.radians(-35),0))
    teks(g,"1996",(0,-0.04,-0.27),0.055,M["tinta"],extrude=0.002)
    return g

# ===== ASET CLAUDE EP5 (paten, bentuk tidak diubah) =====
import gelang_bima_claude as GLG
gelang_root = GLG.buat_gelang_bima()
import bima_kecil_claude as BKC
anak_claude = BKC.buat_bima_kecil(alpha=1.0, pose="menggenggam")
siluet_claude = BKC.buat_bima_kecil(alpha=0.30, pose="menunjuk")
import darto_muda_claude as DM
darto_muda = DM.buat_darto_muda(alpha=1.0)
import interior_gerbong_claude as INT
interior_root = INT.buat_interior_gerbong()
def tampil_root(root,on,loc=None,deg=0,skala=1.0):
    for x in [root]+list(root.children_recursive):
        x.hide_render=not on; x.hide_viewport=not on
    if on and loc is not None:
        root.location=loc; root.rotation_euler=(0,0,math.radians(deg)); root.scale=(skala,)*3
    if not on: root.location=(300,0,0)
def sembunyi_aset():
    for rt in (gelang_root,anak_claude,siluet_claude,darto_muda,interior_root):
        tampil_root(rt,False)
sembunyi_aset()
print("TAHAP aset Claude Ep5 ok",flush=True)
PILIH=sys.argv[sys.argv.index("--")+1:] if "--" in sys.argv else []
MODE_ANIM = bool(PILIH) and PILIH[0] in ("contoh","full","qa","audit")
AUDIT=bool(os.environ.get("AUDIT")) and not MODE_ANIM
def render2(nama,karakter):
    if MODE_ANIM: return
    print("SIAP",nama,flush=True)
    if AUDIT and (not PILIH or nama[5:7] in PILIH):
        import audit_kota_hantu_ep4 as AKH
        AKH.audit_shot_kh(karakter,kamera=cam,label=nama)
    if os.environ.get("NORENDER"): return
    if PILIH and nama[5:7] not in PILIH: return
    if os.environ.get('SMALL'):
        scene.render.resolution_percentage=int(os.environ.get('RESPCT','25')); scene.cycles.samples=int(os.environ.get('SAMPLES','2')); scene.cycles.use_denoising=os.environ.get('DENOISE','0')=='1'
    bpy.context.view_layer.update()
    scene.render.filepath=os.path.join(OUT,nama)
    bpy.ops.render.render(write_still=True); print("STILL",nama,flush=True)
D,B,K="AM_darto","AM_anak_bima","AM_kondektur"
def reset(kereta_tampil=False,pintu=0.0,kond_on=False):
    tampil_karakter(); tampil_kond(kond_on)
    taruh_kereta(tampil=kereta_tampil,pintu=pintu)
    STN.nyalakan_lampu(malam=True); STN.kedip_lampu(7)



# ===== EP5: 25 adegan naskah GPT 29 Des, framing bervariasi =====
# Objek baru gelang/interior/anak: prop sederhana gaya Ep4 (tas/foto/manifest
# juga prop still Ep4) — kode Claude khusus BELUM diminta (subagent tanpa
# browser); dicatat jujur di STATUS untuk paten Claude sebelum render penuh.
def jam1159():
    o=bpy.data.objects.get("STN_jarum_menit")
    if o: o.rotation_euler=(0,math.radians(6),0)
jam1159()
M["karat"]=G.mat_noise("KH5_karat",(0.45,0.26,0.14),(0.28,0.16,0.09),5)
M["hitam"]=G.mat("KH5_hitam",(0.03,0.03,0.05),0.9)
M["merah_lampu"]=emisi("KH5_merah_lampu",(1.0,0.12,0.08),5.0)
M["kaca_anak"]=tembus("KH5_kaca_anak",(0.75,0.85,1.0),0.35,0.5)
def gelang(r,loc,deg=0,skala=1.0):
    # gelang Claude paten: diameter 5,5cm, skala ECU besar
    tampil_root(gelang_root,True,loc,deg,skala*7.0)
    return gelang_root
def manifest5(r,loc,deg,skala=1.0,mode="tinta"):
    g=G.empty("KH5_manifest",r,loc); g.rotation_euler=(0,0,math.radians(deg)); g.scale=(skala,)*3
    box(g,(0,0,0),(0.42,0.02,0.48),M["kayu"]).name="KH5_manifest_papan"
    box(g,(0,-0.022,0),(0.38,0.008,0.44),M["kertas"])
    teks(g,"MANIFEST 48",(0,-0.04,0.38),0.085,M["tinta"],extrude=0.002)
    for i,no in enumerate((45,46,47)):
        z=0.24-i*0.11
        teks(g,"%d. PENUMPANG"%no,(0,-0.04,z),0.07,M["tinta"],extrude=0.002)
        box(g,(0,-0.045,z),(0.28,0.006,0.011),M["merah"],rot=(0,math.radians(5),0))
    if mode=="tinta":
        teks(g,"48. BIMA",(0,-0.04,-0.14),0.10,M["merah_teks"],extrude=0.002)
        sph(g,(0.16,-0.05,-0.28),(0.09,0.015,0.05),M["merah_teks"]).name="KH5_tinta_blob"  # tinta merembes
        teks(g,". . .",(0,-0.04,-0.30),0.09,M["merah_teks"],extrude=0.002)
    elif mode=="darto":
        teks(g,"48. BIMA",(0,-0.04,-0.12),0.09,M["tinta"],extrude=0.002)
        teks(g,"PAK DARTO",(0,-0.07,-0.20),0.085,M["merah_teks"],extrude=0.002).name="KH5_reveal"
        teks(g,"PETUGAS TERAKHIR",(0,-0.07,-0.32),0.052,M["merah_teks"],extrude=0.002).name="KH5_reveal"
    else:
        teks(g,"48. BIMA",(0,-0.04,-0.12),0.09,M["tinta"],extrude=0.002)
        teks(g,"BIMA",(0,-0.07,-0.20),0.09,M["merah_teks"],extrude=0.002).name="KH5_reveal"
        teks(g,"PETUGAS PENGGANTI",(0,-0.07,-0.32),0.052,M["merah_teks"],extrude=0.002).name="KH5_reveal"
    return g
def pegang_manifest5(r,root,deg,skala=1.0,mode="tinta"):
    pose_dua(root); hk,hl=tangan(root),tangan(root,"kiri")
    t=(hk+hl)/2+arah(deg)*0.55; t.z=max(hk.z,hl.z)-0.28
    return manifest5(r,tuple(t),deg,skala,mode)
def interior(r,x0=-4.5,nyala=3):
    # interior gerbong Claude paten: panjang Y 18m diputar ke X, lantai z=1,65
    tampil_root(interior_root,True,(-0.5,-4.6,1.65),90,1.0)
    if not any(o.name.startswith("KH5_lorong") for o in r.children_recursive):
        for i in range(nyala):
            c=cahaya("KH5_lorong%d"%i,(-3.5+i*2.2,-4.6,3.6),70); c.parent=r
def lentera(r,loc):
    g=G.empty("KH5_lentera",r,loc)
    box(g,(0,0,0),(0.11,0.11,0.16),M["besi"])
    sph(g,(0,0,0),(0.075,0.075,0.10),M["lampu"])
    cyl(g,(0,0,0.22),0.02,0.14,M["besi"])
    c=cahaya("KH5_lentera_c",loc,55); c.parent=r
    return g
def klon_anak(nama,skala=0.5,siluet=False):
    # Bima kecil/sosok anak: generator karakter sama, cfg anak_bima
    cfg=dict(nama=nama.replace("AM_",""),pos=(300,0),rot=0,skala=skala,
        kepala_tutup="topi_cap",
        topi_warna=(0.05,0.05,0.08) if siluet else (0.85,0.25,0.2),
        baju=(0.04,0.04,0.07) if siluet else (0.95,0.8,0.2),
        motif_warna=(0.03,0.03,0.05) if siluet else (0.85,0.55,0.1),motif="garis")
    root=G.make_character(cfg)
    if siluet:
        for o in root.children_recursive:
            if o.type=='MESH' and not o.name.startswith("wajah"):
                o.data=o.data.copy(); o.data.materials.clear()
                o.data.materials.append(M["hitam"])
    return root
anak=anak_claude
siluet=siluet_claude
def tampil_klon(root,on):
    tampil_root(root,on)
def reset5(kereta_tampil=False,pintu=0.0,kond_on=False,alpha=0.30):
    sembunyi_aset()
    reset(kereta_tampil,pintu,kond_on)
    KND.set_ghost_alpha(alpha)
    tampil_klon(anak,False); tampil_klon(siluet,False)
D,B,K="AM_darto","AM_anak_bima","AM_kondektur"

# 01 ECU jam 11.59 EPISODE 5
r=grup_baru("s01"); pohon(r,-9,1.5,1.1); lampu_jalan(r,2)
ep5_teks=teks(r,"EPISODE 5",(0,1.0,2.55),0.30,M["kuning"],extrude=0.02)
tampil_grup({"s01"}); reset5(); tampil_karakter(False,False)
bidik((1.6,-3.4,3.2),(0,2.4,2.95),lens=34,energi=32); render2("shot-01.png",[])
# 02 wide peron kosong kabut pohon goyang, Bima+tas
r=grup_baru("s02"); pohon(r,-11.5,2.5,1.1); pohon(r,10,2,1.0); genangan(r,-2.2,-1.8); lampu_jalan(r,2)
tas_tua(r,(-0.4,-1.3,PH),deg=-10)
tampil_grup({"s02"}); reset5(kereta_tampil=True,pintu=1.0)
taruh(bima,-1.1,-1.0,-70); G.gerak_diam_hidup(bima,0.4,expr="kaget"); toleh(bima,-15)
taruh(darto,-0.35,-0.75,-45); G.gerak_diam_hidup(darto,0.4,expr="kaget")
bidik((-5.2,1.0,2.8),(-0.9,-1.3,1.15),lens=32,energi=42); render2("shot-02.png",[D,B])
# 03 tangan Bima buka ritsleting tas close-up
r=grup_baru("s03"); tas_tua(r,(-0.8,-1.35,PH),deg=0,buka=True)
tampil_grup({"s03"}); reset5(kereta_tampil=False)
taruh(bima,-0.15,-0.55,260); pose_dua(bima,"kaget")
tampil_karakter(False,True)
bidik((1.8,-3.7,2.1),(-0.15,-1.05,1.05),lens=34,energi=45); render2("shot-03.png",[B])
# 04 gelang BIMA ECU di atas tas terbuka
r=grup_baru("s04"); tas_tua(r,(-0.8,-1.35,PH),deg=0,buka=True)
tampil_grup({"s04"}); reset5(); gelang(r,(-0.8,-1.58,1.08),deg=0,skala=1.15); tampil_karakter(False,False)
bidik((-0.8,-3.05,1.38),(-0.8,-1.55,1.02),lens=45,energi=48); render2("shot-04.png",[])
# 05 foto lama + gelang sama ECU
r=grup_baru("s05"); foto(r,(-1.05,-1.5,1.25),0,skala=1.5)
tampil_grup({"s05"}); reset5(); gelang(r,(-0.60,-1.72,1.06),deg=0,skala=1.2); tampil_karakter(False,False)
bidik((-0.7,-3.45,1.5),(-0.7,-1.55,1.12),lens=42,energi=48); render2("shot-05.png",[])
# 06 kondektur lorong gerbong lentera berkedip
r=grup_baru("s06"); _int_r=r; interior(r)
tampil_grup({"s06"}); reset5(kereta_tampil=False,pintu=1.0,kond_on=True); interior(r)
taruh(kond,-1.2,-4.6,270,z=1.67); KND.pose_berdiri(); KND.bicara(0.7)
lentera(r,(0.3,-4.3,2.3))
tampil_karakter(False,False)
bidik((-4.8,-4.6,2.6),(0.6,-4.6,2.4),lens=30,energi=45); render2("shot-06.png",[K])
# 07 Bima menoleh kaget dialog
tampil_grup(set()); reset5(kereta_tampil=True,pintu=1.0)
taruh(bima,-2.0,-0.8,-30); G.gerak_bicara(bima,0.4,amp=0.7); toleh(bima,35)
tampil_karakter(False,True)
bidik((-5.4,-2.6,2.1),(-1.9,-0.8,1.45),lens=34,energi=45); render2("shot-07.png",[B])
# 08 kondektur menunjuk foto gemetar, Bima pegang foto
r=grup_baru("s08")
tampil_grup({"s08"}); reset5(kereta_tampil=True,pintu=1.0,kond_on=True)
taruh(kond,-0.4,-2.5,280); KND.pose_menunjuk(); KND.bicara(0.6)
taruh(bima,-2.0,-1.0,-80); pose_dua(bima)
hk,hl=tangan(bima),tangan(bima,"kiri"); t=(hk+hl)/2+arah(-80)*0.48; t.z=max(hk.z,hl.z)-0.05
foto(r,tuple(t),-80,skala=1.2)
tampil_karakter(False,True)
bidik((-5.2,1.0,2.7),(-0.9,-1.9,1.2),lens=32,energi=45); render2("shot-08.png",[B,K])
# 09 flashback peron asap lampu merah penumpang lari
r=grup_baru("s09")
for x,y in ((4.2,0.3),(5.3,-0.5),(6.4,0.2),(7.5,-0.6),(8.6,0.1)):
    sph(r,(x,y,PH+0.80),(0.28,0.20,0.80),M["tinta"]).name="KH5_penumpang"
    sph(r,(x,y,PH+1.85),(0.32,0.32,0.34),M["tinta"]).name="KH5_penumpang"
sph(r,(6.2,-1.8,3.2),(0.22,0.22,0.16),M["merah_lampu"])
c=cahaya("KH5_merah_c",(6.2,-1.8,3.0),70,(1.0,0.2,0.15)); c.parent=r
tampil_grup({"s09"}); reset5(kereta_tampil=True,pintu=1.0)
tampil_root(darto_muda,True); taruh(darto_muda,1.6,-1.6,250); DM.set_pose(darto_muda,"menunjuk")
tampil_karakter(False,False)
bidik((-5.0,-0.2,2.7),(4.6,-1.0,1.4),lens=26,energi=42); render2("shot-09.png",[darto_muda.name])
# 10 Darto muda pintu, anak pegang tangannya
tampil_grup({"s09"}); reset5(kereta_tampil=True,pintu=1.0)
tampil_root(darto_muda,True); taruh(darto_muda,1.2,-2.2,280); DM.set_pose(darto_muda,"genggam_anak")
tampil_karakter(False,False); tampil_klon(anak,True)
taruh(anak,0.25,-1.55,-80,z=PH+0.04); BKC.atur_pose(anak,"menggenggam")
bidik((-4.6,-0.4,2.5),(0.8,-2.0,1.4),lens=28,energi=45); render2("shot-10.png",[darto_muda.name,anak_claude.name])
# 11 genggaman terlepas pintu menutup
tampil_grup({"s09"}); reset5(kereta_tampil=True,pintu=0.35)
tampil_root(darto_muda,True); taruh(darto_muda,1.3,-2.6,275); DM.set_pose(darto_muda,"menunjuk")
tampil_karakter(False,False); tampil_klon(anak,True)
taruh(anak,-0.1,-1.3,-75,z=PH+0.04); BKC.atur_pose(anak,"menangis")
bidik((-4.6,-0.2,2.4),(0.7,-2.1,1.4),lens=28,energi=45); render2("shot-11.png",[darto_muda.name,anak_claude.name])
# 12 Darto muda menangis hantam pintu
tampil_grup({"s09"}); reset5(kereta_tampil=True,pintu=0.0)
tampil_root(darto_muda,True); taruh(darto_muda,-1.0,-2.35,270); DM.set_pose(darto_muda,"hantam_kena")
tampil_karakter(False,False)
bidik((-4.8,-0.7,2.3),(-1.0,-2.4,1.55),lens=34,energi=48); render2("shot-12.png",[darto_muda.name])
# 13 kondektur air mata hitam close-up
r=grup_baru("s13")
tampil_grup({"s13"}); reset5(kereta_tampil=True,pintu=1.0,kond_on=True)
taruh(kond,-0.8,-2.3,280); KND.pose_berdiri(); KND.bicara(0.5)
tampil_karakter(False,False)
bidik((-3.9,-0.8,2.35),(-0.8,-2.3,1.65),lens=38,energi=48); render2("shot-13.png",[K])
# 14 tangan hantu genggam foto bergetar
r=grup_baru("s14"); foto(r,(-1.35,-1.85,1.12),-70,skala=1.35)
tampil_grup({"s14"}); reset5(kereta_tampil=True,pintu=1.0,kond_on=True)
taruh(kond,-0.35,-2.20,275); KND.pose_menunjuk(); KND.bicara(0.4)
taruh(bima,-2.4,-0.9,-80); G.gerak_diam_hidup(bima,0.4,expr="kaget")
tampil_karakter(False,True)
bidik((-5.8,-0.2,2.3),(-1.1,-1.9,1.4),lens=30,energi=45); render2("shot-14.png",[B,K])
# 15 kursi kosong tas bergerak ketukan bawah kursi
r=grup_baru("s15"); _int_r=r; interior(r,nyala=3)
tas_tua(r,(-2.9,-4.15,2.12),deg=12)
for rr in (0.14,0.24):  # ketukan: cincin tipis gelap, bukan cakram putih
    ring=cyl(r,(-2.9,-4.45,1.66),rr,0.004,M["tinta"]); ring.name="KH5_ketuk"; ring.visible_shadow=False
tampil_grup({"s15"}); reset5(kereta_tampil=False,pintu=1.0); interior(r,nyala=3); tampil_karakter(False,False)
bidik((-5.4,-5.0,2.85),(-3.2,-4.05,2.1),lens=30,energi=45); render2("shot-15.png",[])
# 16 manifest 48 tinta merembes ECU
r=grup_baru("s16"); manifest5(r,(-0.8,-1.55,1.2),-80,skala=1.5,mode="tinta")
tampil_grup({"s16"}); reset5(kereta_tampil=True); tampil_karakter(False,False)
bidik((-3.1,-0.2,1.7),(-0.8,-1.55,1.2),lens=38,energi=45); render2("shot-16.png",[])
# 17 manifest PAK DARTO PETUGAS TERAKHIR dipegang Bima, kondektur berbisik
r=grup_baru("s17")
tampil_grup({"s17"}); reset5(kereta_tampil=True,pintu=1.0,kond_on=True)
taruh(bima,-2.05,-1.82,-80); pose_dua(bima); manifest5(r,(-1.35,-1.22,1.22),-90,skala=1.55,mode="darto")
taruh(kond,0.6,-2.35,290); KND.pose_berdiri(); KND.bicara(0.3)
tampil_karakter(False,True)
bidik((-4.5,-1.58,1.65),(-1.35,-1.55,1.2),lens=34,energi=48); render2("shot-17.png",[B])
# 18 pantulan anak di kaca gerbong
r=grup_baru("s18")
box(r,(-1.4,-4.6,1.60),(1.6,1.35,0.05),M["besi"]).name="KH5_peron_gerbong"
box(r,(-1.6,-3.05,2.90),(0.55,0.03,0.35),M["kaca_anak"])
tampil_grup({"s18"}); reset5(kereta_tampil=True,pintu=1.0,kond_on=True)
taruh(kond,-0.6,-2.3,275); KND.pose_berdiri(); KND.bicara(0.0)
tampil_karakter(False,False); tampil_klon(siluet,True)
taruh(siluet,-1.9,-2.65,180,z=PH+0.04); BKC.atur_pose(siluet,"menunjuk")
bidik((-5.4,0.4,2.3),(-1.4,-2.7,1.55),lens=30,energi=45); render2("shot-18.png",[K,siluet_claude.name])
# 19 pintu terbuka kabut hitam lampu mati satu-satu
r=grup_baru("s19"); lampu_jalan(r,1); pohon(r,10,2,1.0)
tampil_grup({"s19"}); reset5(kereta_tampil=True,pintu=1.0)
taruh(bima,-2.6,-0.8,-80); G.gerak_diam_hidup(bima,0.4,expr="kaget")
taruh(darto,-1.55,-1.55,-65); G.gerak_diam_hidup(darto,0.4,expr="kaget")
bidik((-5.6,1.1,2.9),(-1.6,-1.7,1.25),lens=31,energi=42); render2("shot-19.png",[D,B])
# 20 siluet anak ujung gerbong tangan mengarah
r=grup_baru("s20"); _int_r=r; interior(r,nyala=3)
tampil_grup({"s20"}); reset5(kereta_tampil=False,pintu=1.0); interior(r,nyala=3); tampil_karakter(False,False)
tampil_klon(siluet,True)
taruh(siluet,1.9,-4.6,270,z=1.69); BKC.atur_pose(siluet,"menunjuk")
bidik((-1.6,-4.6,2.75),(1.9,-4.6,2.3),lens=34,energi=55); render2("shot-20.png",[siluet_claude.name])
# 21 Darto melangkah, Bima tarik lengan
r=grup_baru("s21")
tampil_grup({"s21"}); reset5(kereta_tampil=True,pintu=1.0,kond_on=True)
taruh(kond,-0.9,-2.4,275); KND.pose_melangkah(); KND.bicara(0.0)
taruh(bima,-2.0,-1.3,-80); G.gerak_menunjuk(bima,0.3,expr="kaget"); toleh(bima,-10)
tampil_karakter(False,True)
bidik((-5.0,0.9,2.7),(-1.0,-2.0,1.25),lens=32,energi=45); render2("shot-21.png",[B,K])
# 22 wajah Darto dialog
tampil_grup({"s21"}); reset5(kereta_tampil=True,pintu=1.0,kond_on=True)
taruh(kond,-0.8,-2.35,280); KND.pose_berdiri(); KND.bicara(0.7)
taruh(bima,-2.0,-1.2,-75); G.gerak_diam_hidup(bima,0.4,expr="kaget")
tampil_karakter(False,True)
bidik((-5.2,-0.3,2.35),(-1.1,-2.2,1.55),lens=30,energi=48); render2("shot-22.png",[B,K])
# 23 Darto masuk pintu membanting, dua sosok anak belakang kaca
r=grup_baru("s23")
box(r,(-1.4,-4.6,1.60),(1.6,1.35,0.05),M["besi"]).name="KH5_peron_gerbong"
box(r,(-2.1,-3.05,2.90),(0.45,0.03,0.35),M["kaca_anak"])
box(r,(-0.7,-3.05,2.90),(0.45,0.03,0.35),M["kaca_anak"])
tampil_grup({"s23"}); reset5(kereta_tampil=True,pintu=0.0,kond_on=True)
taruh(kond,-0.7,-2.15,330,z=PH+0.04); KND.pose_berdiri(); KND.bicara(0.0)
tampil_karakter(False,True); tampil_klon(siluet,True)
taruh(siluet,-1.7,-2.65,180,z=PH+0.04); BKC.atur_pose(siluet,"menunjuk")
taruh(bima,-2.7,-1.0,-80); G.gerak_diam_hidup(bima,0.4,expr="kaget")
bidik((-5.8,1.2,3.1),(-1.0,-2.2,1.3),lens=30,energi=45); render2("shot-23.png",[B,K,siluet_claude.name])
# 24 manifest berubah BIMA PETUGAS PENGGANTI, Bima teriak
r=grup_baru("s24")
tampil_grup({"s24"}); reset5(kereta_tampil=True,pintu=0.0)
taruh(bima,-2.05,-1.82,-80); pose_dua(bima); manifest5(r,(-1.35,-1.22,1.18),-90,skala=1.55,mode="pengganti")
tampil_karakter(False,True)
bidik((-4.5,-1.58,1.62),(-1.35,-1.55,1.16),lens=34,energi=48); render2("shot-24.png",[B])
# 25 kereta bergerak tanpa masinis jam 11.59 BERSAMBUNG EPISODE 6
jam1159()
r=grup_baru("s25"); lampu_jalan(r,2)
box(r,(-1.4,-4.6,1.60),(1.6,1.35,0.05),M["besi"]).name="KH5_peron_gerbong"; pohon(r,-12.5,2.5,1.1)
bersambung_teks=teks(r,"BERSAMBUNG\nEPISODE 6",(-0.6,-0.6,3.7),0.60,M["kuning"],rot=(math.radians(90),0,math.radians(-100)),extrude=0.02)
tampil_grup({"s25"}); reset5(kereta_tampil=True,pintu=0.0,kond_on=True)
taruh(kond,-3.6,-2.65,300,z=PH+0.04); KND.pose_menunjuk(); KND.bicara(0.0)
taruh(bima,-5.5,-1.1,-70); G.gerak_diam_hidup(bima,0.4,expr="kaget")
tampil_karakter(False,True); tampil_klon(siluet,True)
taruh(siluet,-4.7,-0.5,-70,z=PH+0.04); BKC.atur_pose(siluet,"menunjuk")
bidik((-11.2,-0.6,3.1),(-2.8,-2.1,1.8),lens=26,energi=42); render2("shot-25.png",[B,K,siluet_claude.name])
print("SELESAI_BANGUN_EP5",flush=True)

# ================= ENGINE ANIMASI EP5: 25 adegan, 24fps =================
# Hard cut antar adegan; dalam adegan gerak cekatan pose-to-pose
# kontinu (fase gerak = u + offset tetap, posisi root bergerak halus,
# skala tetap, tidak ada karakter muncul/hilang/membesar tiba-tiba:
# yang tampil per adegan sama seperti still ronde 3, posisi dunia
# antar shot berurutan dipertahankan). Dialog mulut bergerak
# (amp_dialog), narasi mulut tutup. Lampu peron/jalan/lentera/
# interior berkedip horor, lampu mati satu-satu shot 19/20, pohon
# angin sepoi, genangan beriak, kabut volumetrik tipis env KABUT
# (GitHub 0.010, densitas berdenyut halus), tas bergerak + ketukan
# shot 15, tinta manifest merembes shot 16, pintu gerbong membuka
# shot 19 / menutup shot 11 / membanting shot 23, kereta bergerak
# akhir shot 25 roda berputar jarak/radius (KRT.gerakkan, sepur
# 1435), kondektur alpha 0,30 pose Claude, anak/darto muda pose
# Claude, kepala menoleh + mata mengikuti lawan bicara (toleh).
import time as _time
scene.render.fps = FPS
scene.render.resolution_x = int(os.environ.get("RES_X", "720"))
scene.render.resolution_y = int(os.environ.get("RES_Y", "1280"))
scene.render.resolution_percentage = 100
scene.cycles.samples = int(os.environ.get("SAMPLES", "8"))
scene.cycles.use_denoising = os.environ.get("DENOISE", "1") == "1"
scene.cycles.transparent_max_bounces = 12
if os.environ.get("THREADS"):
    scene.render.threads_mode = 'FIXED'
    scene.render.threads = int(os.environ["THREADS"])
G.pastikan_lipsync(darto); G.pastikan_lipsync(bima)
KND.set_ghost_alpha(0.30)

GRUP_SHOT = {1:"s01",2:"s02",3:"s03",4:"s04",5:"s05",6:"s06",7:None,
             8:"s08",9:"s09",10:"s09",11:"s09",12:"s09",13:"s13",
             14:"s14",15:"s15",16:"s16",17:"s17",18:"s18",19:"s19",
             20:"s20",21:"s21",22:"s21",23:"s23",24:"s24",25:"s25"}
KARAKTER_SHOT = {1:[],2:[D,B],3:[B],4:[],5:[],6:[K],7:[B],8:[B,K],
                 9:[darto_muda.name],10:[darto_muda.name,anak_claude.name],
                 11:[darto_muda.name,anak_claude.name],12:[darto_muda.name],
                 13:[K],14:[B,K],15:[],16:[],17:[B],
                 18:[K,siluet_claude.name],19:[D,B],20:[siluet_claude.name],
                 21:[B,K],22:[B,K],23:[B,K,siluet_claude.name],24:[B],
                 25:[B,K,siluet_claude.name]}
# kamera still ronde 3 persis: pos, target, lens, energi
KAMERA = {
 1:((1.6,-3.4,3.2),(0,2.4,2.95),34,32),
 2:((-5.2,1.0,2.8),(-0.9,-1.3,1.15),32,42),
 3:((1.8,-3.7,2.1),(-0.15,-1.05,1.05),34,45),
 4:((-0.8,-3.05,1.38),(-0.8,-1.55,1.02),45,48),
 5:((-0.7,-3.45,1.5),(-0.7,-1.55,1.12),42,48),
 6:((-4.8,-4.6,2.6),(0.6,-4.6,2.4),30,45),
 7:((-5.4,-2.6,2.1),(-1.9,-0.8,1.45),34,45),
 8:((-5.2,1.0,2.7),(-0.9,-1.9,1.2),32,45),
 9:((-5.0,-0.2,2.7),(4.6,-1.0,1.4),26,42),
 10:((-4.6,-0.4,2.5),(0.8,-2.0,1.4),28,45),
 11:((-4.6,-0.2,2.4),(0.7,-2.1,1.4),28,45),
 12:((-4.8,-0.7,2.3),(-1.0,-2.4,1.55),34,48),
 13:((-3.9,-0.8,2.35),(-0.8,-2.3,1.65),38,48),
 14:((-5.8,-0.2,2.3),(-1.1,-1.9,1.4),30,45),
 15:((-5.4,-5.0,2.85),(-3.2,-4.05,2.1),30,45),
 16:((-3.1,-0.2,1.7),(-0.8,-1.55,1.2),38,45),
 17:((-4.5,-1.58,1.65),(-1.35,-1.55,1.2),34,48),
 18:((-5.4,0.4,2.3),(-1.4,-2.7,1.55),30,45),
 19:((-5.6,1.1,2.9),(-1.6,-1.7,1.25),31,42),
 20:((-1.6,-4.6,2.75),(1.9,-4.6,2.3),34,55),
 21:((-5.0,0.9,2.7),(-1.0,-2.0,1.25),32,45),
 22:((-5.2,-0.3,2.35),(-1.1,-2.2,1.55),30,48),
 23:((-5.8,1.2,3.1),(-1.0,-2.2,1.3),30,45),
 24:((-4.5,-1.58,1.62),(-1.35,-1.55,1.16),34,48),
 25:((-11.2,-0.6,3.1),(-2.8,-2.1,1.8),26,42)}
KERETA_SHOT = {2,7,8,9,10,11,12,13,14,16,17,18,19,21,22,23,24,25}

def _halus(x):
    x = max(0.0, min(1.0, x)); return x*x*x*(x*(x*6-15)+10)
def _lerp(a, b, k):
    if isinstance(a, (tuple, list)):
        return tuple(x+(y-x)*k for x, y in zip(a, b))
    return a+(b-a)*k
def _acak(seed, seg):
    v = math.sin(seed*127.1+seg*311.7)*43758.5453
    return v-math.floor(v)
def kedip(seed, t, parah):
    """Kedip horor tidak beraturan (engine Ep1-Ep4)."""
    if parah <= 0.01: return 1.0
    seg = int(t*14+seed*0.37)
    r = _acak(seed, seg); r2 = _acak(seed+500, seg)
    if _acak(seed+900, int(t*2.2+seed*0.11)) < 0.07*parah:
        return 0.05+0.15*r2
    if r < 0.17*parah: return 0.03+0.22*r2
    if r < 0.43*parah: return 0.32+0.45*r2
    return 0.86+0.14*math.sin(t*23+seed*1.7)
def bicara_aktif(shot, siapa, t):
    return any(a == shot and b == siapa and c <= t <= d
               for a, b, c, d in DIALOG)
def amp_dialog(t):
    if t <= 0: return 0.0
    gerbang = 0.0 if (t*0.9) % 1.0 > 0.82 else 1.0
    return gerbang*max(0.0, 0.55+0.45*math.sin(t*2*math.pi*3.1)
                       * math.sin(t*2*math.pi*0.83+1.0))

# ---------- registri prop bergerak ----------
def _anak_grup(nama):
    return list(grup[nama].children_recursive) if nama in grup else []
def _cari(nama_grup, awalan):
    return [o for o in _anak_grup(nama_grup) if o.name.startswith(awalan)]
POHON = {}; RIAK = {}; BOLA_JALAN = {}; CAHAYA_JALAN = {}
TAS = {}; FOTO = {}; MANIFEST = {}; LENTERA = {}; CAHAYA_GRUP = {}
for _gn in set(v for v in GRUP_SHOT.values() if v):
    for _o in _anak_grup(_gn):
        if _o.name.startswith("KH4_pohon") and _o.parent is grup[_gn]:
            POHON.setdefault(_gn, []).append(_o)
        if _o.name.startswith("KH4_riak"):
            RIAK.setdefault(_gn, []).append((_o, tuple(_o.scale)))
        if _o.name.startswith("KH4_bola_lampu_jalan"):
            _m = _o.data.materials[0].copy(); _o.data.materials[0] = _m
            _bs = [n for n in _m.node_tree.nodes
                   if n.type == 'BSDF_PRINCIPLED'][0]
            BOLA_JALAN.setdefault(_gn, []).append((_o.location.x, _bs))
        if _o.type == 'LIGHT' and _o.name.startswith("KH4_lj"):
            CAHAYA_JALAN.setdefault(_gn, {})[_o.location.x] = _o
        if _o.type == 'LIGHT':
            CAHAYA_GRUP.setdefault(_gn, []).append(_o)
        if _o.name.startswith("KH4_tas") and _o.type == 'EMPTY' \
                and _o.parent is grup[_gn]:
            TAS.setdefault(_gn, []).append(_o)
        if _o.name.startswith("KH4_foto") and _o.type == 'EMPTY' \
                and _o.parent is grup[_gn]:
            FOTO.setdefault(_gn, []).append(_o)
        if _o.name.startswith("KH5_manifest") and _o.type == 'EMPTY' \
                and _o.parent is grup[_gn]:
            MANIFEST.setdefault(_gn, []).append(_o)
        if _o.name.startswith("KH5_lentera") and _o.type == 'EMPTY' \
                and _o.parent is grup[_gn]:
            LENTERA.setdefault(_gn, []).append(_o)
for _gn in BOLA_JALAN: BOLA_JALAN[_gn].sort()
PENUMPANG = _cari("s09", "KH5_penumpang")
PENUMPANG_POS = [tuple(o.location) for o in PENUMPANG]
KETUK = _cari("s15", "KH5_ketuk")
TINTA_BLOB = (_cari("s16", "KH5_tinta_blob") or [None])[0]
TINTA_BLOB_SKALA = tuple(TINTA_BLOB.scale) if TINTA_BLOB else (1, 1, 1)
REVEAL = {gn: _cari(gn, "KH5_reveal") for gn in ("s17", "s24")}
EP5_TEKS = ep5_teks; BERSAMBUNG = bersambung_teks
JARUM_MENIT = bpy.data.objects.get("STN_jarum_menit")
JARUM_JAM = bpy.data.objects.get("STN_jarum_jam")
KABUT_DASAR = float(os.environ.get("KABUT", "0"))

_grup_aktif = [None]
def aktifkan(shot):
    gn = GRUP_SHOT[shot]
    if _grup_aktif[0] != gn:
        tampil_grup({gn} if gn else set())
        for nama, r in grup.items():
            r.location = (0, 0, 0) if nama == gn else (0, 0, -60)
        _grup_aktif[0] = gn
    return gn

def lengan_dua(root):
    d = G._parts(root)
    d["lengan_kanan"].rotation_euler = (math.radians(-62),
                                        math.radians(-20), math.radians(-8))
    d["lengan_kiri"].rotation_euler = (math.radians(-62),
                                       math.radians(20), math.radians(8))
    for k in ("siku_kanan", "siku_kiri"):
        d[k].rotation_euler = (math.radians(-28), 0, 0)
def prop_dua_tangan(obj, root, deg, jarak, dz):
    hk, hl = tangan(root), tangan(root, "kiri")
    t = (hk+hl)/2 + arah(deg)*jarak
    t.z = max(hk.z, hl.z) + dz
    obj.location = tuple(t)
    obj.rotation_euler = (0, 0, math.radians(deg))

def alam(gn, t, u):
    """Elemen hidup: pohon angin sepoi + genangan beriak."""
    for i, p in enumerate(POHON.get(gn, [])):
        p.rotation_euler = (0.013*math.sin(t*0.9+i*1.7), 0,
                            0.011*math.sin(t*0.7+i*2.3))
    for i, (o, skala0) in enumerate(RIAK.get(gn, [])):
        f = (u*0.45 + i*0.33) % 1.0
        s = 0.55 + 0.85*f
        o.scale = (skala0[0]*s, skala0[1]*s, skala0[2])
def lampu_jalan_anim(gn, t, mode="kedip", p=0.0):
    """mode: kedip | padam_satu_satu (shot 19)"""
    for i, (lx, bs) in enumerate(BOLA_JALAN.get(gn, [])):
        if mode == "padam_satu_satu":
            f = (0.03 if p > 0.25+0.22*i else 1.0)*kedip(60+i, t, 0.55)
        else:
            f = kedip(60+i, t, 0.4)
        bs.inputs["Emission Strength"].default_value = 6.0*f
        c = CAHAYA_JALAN.get(gn, {}).get(lx)
        if c: c.data.energy = 60*f
def cahaya_grup_anim(gn, t, p=0.0, padam_satu_satu=False):
    """Lentera/interior/merah flashback berkedip; shot 20 padam urut."""
    for i, c in enumerate(CAHAYA_GRUP.get(gn, [])):
        if c.name.startswith("KH4_lj"): continue
        dasar = 70.0 if "lorong" in c.name or "merah" in c.name else 55.0
        f = kedip(70+i, t, 0.45)
        if padam_satu_satu and p > 0.2+0.25*i: f *= 0.04
        c.data.energy = dasar*f
def kereta_anim(shot, u, t):
    """Kereta diam di peron; pintu membuka/menutup/membanting;
    shot 25 bergerak pergi tanpa masinis (roda jarak/radius)."""
    tampil = shot in KERETA_SHOT
    for o in bpy.data.objects:
        if o.name.startswith("KRT_"): o.hide_render = not tampil
    if not tampil:
        krt_root.location = (300.0, -4.6, 0.40); return
    krt_root.location = (14.0, -4.6, 0.40); krt_root.rotation_euler = (0, 0, 0)
    dur = DURASI[shot-1]; p = u/dur
    jarak, pintu = 0.0, 1.0
    if shot == 11:      # genggaman terlepas, pintu menutup membanting akhir
        pintu = 1.0-_halus((p-0.25)/0.55)
    elif shot in (12, 24):
        pintu = 0.0
    elif shot == 19:    # pintu terbuka sendiri, kabut hitam
        pintu = 0.15+0.85*_halus((p-0.15)/0.5)
    elif shot == 23:    # Darto masuk, pintu membanting di tengah shot
        pintu = 1.0-_halus((p-0.35)/0.12)
        if 0.47 < p < 0.60:  # getaran bantingan
            pintu = abs(0.03*math.sin((p-0.47)*90.0))*(1.0-(p-0.47)/0.13)
    elif shot == 25:    # kereta bergerak pergi, makin cepat
        pintu = 0.0
        jarak = -16.0*_halus((p-0.12)/0.85)**1.4
    KRT.gerakkan(jarak)                    # roda rot.y = jarak/jari
    KRT.buka_pintu_gerbong(pintu, sisi='Ki')
    KRT.nyalakan_lampu(malam=True)
    parah = 0.65 if shot == 19 else 0.35
    for nama, kuat in (("KRT_LensaUtama", 25.0),
                       ("KRT_JendelaGerbong", 2.2),
                       ("KRT_LampuEkor", 4.0)):
        m = bpy.data.materials.get(nama)
        if m:
            f = kedip(41, t, parah)
            if shot == 19 and p > 0.7: f *= 0.15
            m.node_tree.nodes["Principled BSDF"].inputs[
                "Emission Strength"].default_value = kuat*f
def jam_anim(shot, u, t):
    """Jam tetap 11.59 sepanjang episode, jarum bergetar halus."""
    if JARUM_MENIT is None: return
    deg = 6.0+0.35*math.sin(t*2.1)
    JARUM_MENIT.rotation_euler = (0, math.radians(deg), 0)
    if JARUM_JAM:
        JARUM_JAM.rotation_euler = (0, math.radians(deg/12.0), 0)
def kond_taruh(x, y, deg, u, pose, bicara_amp=0.0, z=PH+0.040,
               gemetar=0.0):
    """Kondektur hantu: pose Claude + goyang halus, alpha 0,30."""
    goyang = 2.2*math.sin(u*0.8)+gemetar*math.sin(u*17.0)
    taruh(kond, x, y, deg+goyang, z=z)
    kond.location.z += 0.012*math.sin(u*1.6)   # melayang halus hantu
    if pose == "menunjuk": KND.pose_menunjuk(bake=False)
    elif pose == "melangkah": KND.pose_melangkah(fase=u*3.4, bake=False)
    else: KND.pose_berdiri(bake=False)
    KND.bicara(bicara_amp)
def mulut_anak(root, amp):
    """Mulut anak Claude: shapekey tutup 1=tertutup."""
    kb = BKC.sendi_dari(root)["kepala"].data.shape_keys.key_blocks
    for nama in ("nangis", "samar"):
        if nama in kb: kb[nama].value = 0.0
    if "tutup" in kb: kb["tutup"].value = max(0.0, 1.0-amp)

def pose_shot(shot, u):
    dur = DURASI[shot-1]; p = u/dur; t = MULAI[shot-1]+u
    gn = aktifkan(shot)
    kereta_anim(shot, u, t); jam_anim(shot, u, t)
    STN.nyalakan_lampu(malam=True)
    STN.kedip_lampu(int(t*FPS))            # lampu peron kedip horor
    if shot == 19:                          # lampu mati satu-satu
        for i in range(1, 5):
            f = 0.03 if p > 0.15+0.2*i else 1.0
            STN._atur_lampu(i, f*kedip(30+i, t, 0.6))
    if gn:
        alam(gn, t, u)
        lampu_jalan_anim(gn, t, "padam_satu_satu" if shot == 19 else "kedip", p)
        cahaya_grup_anim(gn, t, p, padam_satu_satu=(shot == 20))
    if KABUT_DASAR > 0:                     # kabut volumetrik tipis
        KABUT_NODE.inputs['Density'].default_value = \
            KABUT_DASAR*(0.85+0.30*math.sin(t*0.35))
    amp = {}
    for _a, _b, _c, _d in DIALOG:
        if _a == shot and _c <= t <= _d:
            amp[_b] = amp_dialog(t-_c)
    kond_on = shot in (6, 8, 13, 14, 17, 18, 21, 22, 23, 25)
    tampil_kond(kond_on)
    if not kond_on: KND.bicara(0.0)
    # aset Claude per shot (sama still ronde 3)
    tampil_root(gelang_root, shot in (4, 5))
    tampil_root(interior_root, shot in (6, 15, 20))
    if shot in (6, 15, 20):
        interior_root.location = (-0.5, -4.6, 1.65)
        interior_root.rotation_euler = (0, 0, math.radians(90))
        interior_root.scale = (1.0, 1.0, 1.0)
        try: INT.buka_pintu(55.0+25.0*math.sin(u*0.7))  # pintu ujung berayun
        except Exception: pass
    tampil_root(darto_muda, shot in (9, 10, 11, 12))
    tampil_root(anak_claude, shot in (10, 11))
    tampil_root(siluet_claude, shot in (18, 20, 23, 25))
    d_on = shot in (2, 19); b_on = shot in (2, 3, 7, 8, 14, 17, 19, 21,
                                           22, 23, 24, 25)
    tampil_karakter(d_on, b_on)
    if not d_on: darto.location = (300, 300, 0)
    if not b_on: bima.location = (320, 300, 0)

    if shot == 1:      # ECU jam 11.59, EPISODE 5 besar 0-3 dtk
        tampil_ep = u <= 3.0
        EP5_TEKS.hide_render = not tampil_ep
        s = 0.6+0.4*_halus(u/0.45)
        EP5_TEKS.scale = (s, s, s)
    elif shot == 2:    # peron kosong, Bima+Darto menatap tas tua
        taruh(bima, -1.1, -1.0, -70)
        G.gerak_diam_hidup(bima, u+0.4, expr="kaget")
        toleh(bima, -15+6*math.sin(u*0.9))
        taruh(darto, -0.35, -0.75, -45)
        G.gerak_diam_hidup(darto, u+0.4, expr="kaget")
        toleh(darto, 8*math.sin(u*0.8+1.0))
        if TAS.get(gn):  # tas bergetar halus, tutup mulai terangkat akhir
            tas = TAS[gn][0]
            tas.location = (-0.4, -1.3, PH+0.006*math.sin(u*5.0)*_halus(p-0.5))
            tas.rotation_euler = (0, 0, math.radians(-10+2*math.sin(u*5.0)*_halus(p-0.5)))
    elif shot == 3:    # tangan Bima membuka ritsleting tas
        taruh(bima, -0.15, -0.55, 260)
        if bicara_aktif(shot, "bima", t):
            G.gerak_bicara(bima, u, semangat=0.6, amp=amp.get("bima", 0))
        else:
            G.gerak_diam_hidup(bima, u+0.4, expr="kaget")
        lengan_dua(bima)
        d = G._parts(bima)   # tangan kanan menarik ritsleting bolak-balik
        d["lengan_kanan"].rotation_euler = (
            math.radians(-62+14*math.sin(u*2.6)), math.radians(-20),
            math.radians(-8))
        toleh(bima, 10*math.sin(u*1.1))
        if TAS.get(gn):
            tutup = list(TAS[gn][0].children)[1]
            tutup.rotation_euler = (math.radians(
                -20-45*_halus(u/(dur*0.7))), 0, 0)
    elif shot == 4:    # gelang BIMA ECU di atas tas terbuka
        gelang_root.location = (-0.8, -1.58, 1.08+0.008*math.sin(u*1.8))
        gelang_root.rotation_euler = (0, 0, math.radians(4*math.sin(u*0.7)))
        gelang_root.scale = (8.05,)*3
    elif shot == 5:    # foto lama + gelang sama ECU
        gelang_root.location = (-0.60, -1.72, 1.06+0.008*math.sin(u*1.8+1))
        gelang_root.rotation_euler = (0, 0, math.radians(4*math.sin(u*0.7+1)))
        gelang_root.scale = (8.4,)*3
        if FOTO.get(gn):
            FOTO[gn][0].rotation_euler = (math.radians(2*math.sin(u*0.9)),
                                          0, 0)
    elif shot == 6:    # kondektur lorong gerbong, lentera berkedip
        maju = 0.55*_halus(u/(dur*0.85))
        kond_taruh(-1.2-maju, -4.6, 270, u, "melangkah",
                   amp.get("kondektur", 0), z=1.67)
        if LENTERA.get(gn):  # lentera berayun, cahaya kedip di cahaya_grup
            lt = LENTERA[gn][0]
            lt.location = (0.3, -4.3, 2.3+0.03*math.sin(u*2.2))
            lt.rotation_euler = (0.06*math.sin(u*2.2), 0, 0)
    elif shot == 7:    # Bima menoleh kaget dialog
        taruh(bima, -2.0, -0.8, -30)
        if bicara_aktif(shot, "bima", t):
            G.gerak_bicara(bima, u, semangat=0.75, amp=amp.get("bima", 0))
        else:
            G.gerak_kaget(bima, u)
        toleh(bima, 35*_halus(u/0.5)+4*math.sin(u*1.4))
    elif shot == 8:    # kondektur menunjuk foto gemetar
        kond_taruh(-0.4, -2.5, 280, u, "menunjuk",
                   amp.get("kondektur", 0), gemetar=1.6)
        taruh(bima, -2.0, -1.0, -80)
        G.gerak_diam_hidup(bima, u+0.4, expr="kaget"); lengan_dua(bima)
        toleh(bima, -12+5*math.sin(u*1.0))
        if FOTO.get(gn):
            prop_dua_tangan(FOTO[gn][0], bima, -80, 0.48, -0.05)
            FOTO[gn][0].rotation_euler = (
                0.02*math.sin(u*13.0), 0, math.radians(-80))
    elif shot == 9:    # flashback: penumpang lari, lampu merah
        lari = 1.6*_halus(u/(dur*0.9))
        for o, pos0 in zip(PENUMPANG, PENUMPANG_POS):
            o.location = (pos0[0]+lari, pos0[1]-0.2*_halus(p),
                          pos0[2]+0.04*abs(math.sin(u*4.5+pos0[0]*2)))
        taruh(darto_muda, 1.6, -1.6, 250)
        DM.set_pose(darto_muda, "menunjuk")
    elif shot == 10:   # Darto muda + anak pegang tangannya
        taruh(darto_muda, 1.2, -2.2, 280)
        DM.set_pose(darto_muda, "genggam_anak")
        taruh(anak_claude, 0.25, -1.55, -80, z=PH+0.04)
        anak_claude.location.z += 0.008*max(0.0,math.sin(u*2.4))  # napas/isak, anti-tenggelam audit
        BKC.atur_pose(anak_claude, "menggenggam")
    elif shot == 11:   # genggaman terlepas, pintu menutup, anak menangis
        taruh(darto_muda, 1.3, -2.6, 275)
        DM.set_pose(darto_muda, "menunjuk")
        lepas = 0.55*_halus((p-0.2)/0.6)
        taruh(anak_claude, -0.1-lepas, -1.3+0.15*lepas, -75, z=PH+0.04)
        BKC.atur_pose(anak_claude, "menangis")
        if bicara_aktif(shot, "anak", t):
            mulut_anak(anak_claude, amp.get("anak", 0))
    elif shot == 12:   # Darto muda menangis hantam pintu
        taruh(darto_muda, -1.0, -2.35, 270)
        fase = int(u/0.45) % 2
        DM.set_pose(darto_muda, "hantam_kena" if fase else "hantam_siap")
        if bicara_aktif(shot, "darto_muda", t):
            DM.set_mulut(darto_muda, "buka", amp.get("darto_muda", 0))
    elif shot == 13:   # kondektur air mata hitam close-up dialog
        kond_taruh(-0.8, -2.3, 280, u, "berdiri", amp.get("kondektur", 0))
    elif shot == 14:   # tangan hantu + foto bergetar dialog
        kond_taruh(-0.35, -2.20, 275, u, "menunjuk",
                   amp.get("kondektur", 0), gemetar=1.2)
        taruh(bima, -2.4, -0.9, -80)
        G.gerak_diam_hidup(bima, u+0.4, expr="kaget")
        toleh(bima, -10+5*math.sin(u*1.1))
        if FOTO.get(gn):
            f = FOTO[gn][0]
            f.location = (-1.35, -1.85, 1.12+0.01*math.sin(u*11.0))
            f.rotation_euler = (0.03*math.sin(u*11.0), 0, math.radians(-70))
    elif shot == 15:   # kursi kosong, tas bergerak, ketukan bawah kursi
        if TAS.get(gn):
            tas = TAS[gn][0]
            ketuk = abs(math.sin(u*3.6))
            tas.location = (-2.9+0.04*math.sin(u*3.6), -4.15,
                            2.12+0.02*ketuk)
            tas.rotation_euler = (0, 0, math.radians(12+5*math.sin(u*3.6)))
        for i, ring in enumerate(KETUK):
            s = 0.6+0.9*((u*0.8+i*0.5) % 1.0)
            ring.scale = (s, s, 1.0)
    elif shot == 16:   # manifest 48, tinta merembes ECU
        if MANIFEST.get(gn):
            m = MANIFEST[gn][0]
            m.rotation_euler = (0.015*math.sin(u*7.0), 0,
                                math.radians(-80+1.5*math.sin(u*0.9)))
        if TINTA_BLOB:   # tinta membesar merembes ke bawah papan
            s = 0.35+0.85*_halus(u/(dur*0.85))
            TINTA_BLOB.scale = (TINTA_BLOB_SKALA[0]*s,
                                TINTA_BLOB_SKALA[1],
                                TINTA_BLOB_SKALA[2]*(0.5+s))
            TINTA_BLOB.location.z = -0.28-0.05*_halus(u/(dur*0.85))
    elif shot == 17:   # manifest PAK DARTO, kondektur berbisik
        taruh(bima, -2.05, -1.82, -80)
        G.gerak_diam_hidup(bima, u+0.4, expr="kaget"); lengan_dua(bima)
        toleh(bima, 14*math.sin(u*0.9))
        if MANIFEST.get(gn):
            m = MANIFEST[gn][0]
            m.location = (-1.35, -1.22, 1.22+0.008*math.sin(u*9.0))
            m.rotation_euler = (0.02*math.sin(u*9.0), 0, math.radians(-90))
        for o in REVEAL["s17"]:  # baris reveal tinta muncul
            s = 0.25+0.75*_halus(u/(dur*0.45)); o.scale = (s, s, s)
        kond_taruh(0.6, -2.35, 290, u, "berdiri",
                   amp.get("kondektur", 0)*0.6)
    elif shot == 18:   # pantulan anak di kaca, dialog anak
        kond_taruh(-0.6, -2.3, 275, u, "berdiri", 0.0)
        taruh(siluet_claude, -1.9, -2.65, 180, z=PH+0.04)
        siluet_claude.location.z += 0.01*max(0.0,math.sin(u*1.7))
        BKC.atur_pose(siluet_claude, "menunjuk")
        if bicara_aktif(shot, "anak", t):
            mulut_anak(siluet_claude, amp.get("anak", 0))
    elif shot == 19:   # pintu terbuka, lampu mati satu-satu
        taruh(bima, -2.6, -0.8, -80)
        G.gerak_diam_hidup(bima, u+0.4, expr="kaget")
        toleh(bima, -14+5*math.sin(u*1.0))
        taruh(darto, -1.55, -1.55, -65)
        G.gerak_diam_hidup(darto, u+0.4, expr="kaget")
        toleh(darto, -10+5*math.sin(u*0.9+1))
    elif shot == 20:   # siluet anak ujung gerbong tangan mengarah
        maju = 0.25*_halus(u/(dur*0.9))  # audit: 0,7 tembus sandaran bangku
        taruh(siluet_claude, 1.9-maju, -4.6, 270, z=1.69)
        siluet_claude.location.z += 0.01*max(0.0,math.sin(u*1.6))
        BKC.atur_pose(siluet_claude, "menunjuk")
    elif shot == 21:   # Darto melangkah, Bima tarik lengan dialog
        langkah = 0.35*_halus(u/(dur*0.8))
        kond_taruh(-0.9, -2.4-langkah, 275, u, "melangkah", 0.0)
        taruh(bima, -2.0, -1.3, -80)
        if bicara_aktif(shot, "bima", t):
            G.gerak_bicara(bima, u, semangat=0.75, amp=amp.get("bima", 0))
        else:
            G.gerak_menunjuk(bima, u+0.3, expr="kaget")
        toleh(bima, -10+4*math.sin(u*1.3))
    elif shot == 22:   # wajah Darto dialog
        kond_taruh(-0.8, -2.35, 280, u, "berdiri", amp.get("kondektur", 0))
        taruh(bima, -2.0, -1.2, -75)
        G.gerak_diam_hidup(bima, u+0.4, expr="kaget")
        toleh(bima, -12+5*math.sin(u*1.0))
    elif shot == 23:   # Darto masuk, pintu membanting, sosok anak
        masuk = _halus((p-0.05)/0.35)
        kond_taruh(-0.7, -2.15-0.55*masuk, 330-45*masuk, u,
                   "melangkah" if p < 0.45 else "berdiri", 0.0)
        taruh(siluet_claude, -1.7, -2.65, 180, z=PH+0.04)
        siluet_claude.location.z += 0.01*max(0.0,math.sin(u*1.7))
        BKC.atur_pose(siluet_claude, "menunjuk")
        taruh(bima, -2.7, -1.0, -80)
        if p > 0.47: G.gerak_kaget(bima, u-dur*0.47)
        else: G.gerak_diam_hidup(bima, u+0.4, expr="kaget")
        toleh(bima, -12+4*math.sin(u*1.2))
    elif shot == 24:   # manifest BIMA PETUGAS PENGGANTI, Bima teriak
        taruh(bima, -2.05, -1.82, -80)
        if bicara_aktif(shot, "bima", t):
            G.gerak_bicara(bima, u, semangat=0.9, amp=amp.get("bima", 0))
        else:
            G.gerak_kaget(bima, u)
        lengan_dua(bima); toleh(bima, 8*math.sin(u*1.6))
        if MANIFEST.get(gn):
            m = MANIFEST[gn][0]
            m.location = (-1.35, -1.22, 1.18+0.012*math.sin(u*12.0))
            m.rotation_euler = (0.03*math.sin(u*12.0), 0, math.radians(-90))
        for o in REVEAL["s24"]:
            s = 0.25+0.75*_halus(u/(dur*0.4)); o.scale = (s, s, s)
    elif shot == 25:   # kereta bergerak, jam 11.59, BERSAMBUNG EP 6
        s = 0.5+0.5*_halus((u-(dur-3.2))/0.5)
        BERSAMBUNG.scale = (s, s, s)
        BERSAMBUNG.hide_render = u < dur-3.2
        ketuk = 1.8*math.sin(u*6.0) if u > dur-3.2 else 0.0
        kond_taruh(-3.6, -2.65, 300, u, "menunjuk", 0.0, gemetar=ketuk)
        taruh(bima, -5.45, -0.70, -70)  # audit: menjauh tiang kota (-5,7)
        G.gerak_diam_hidup(bima, u+0.4, expr="kaget")
        toleh(bima, -16+6*math.sin(u*0.8))
        taruh(siluet_claude, -4.7, -0.5, -70, z=PH+0.04)
        siluet_claude.location.z += 0.01*max(0.0,math.sin(u*1.6))
        BKC.atur_pose(siluet_claude, "menunjuk")
        if bicara_aktif(shot, "anak", t):  # bisikan di belakang Bima
            mulut_anak(siluet_claude, amp.get("anak", 0))
    G.set_lipsync(darto, amp.get("darto", 0.0))
    G.set_lipsync(bima, amp.get("bima", 0.0))
    pos, target, lens, energi = KAMERA[shot]
    _dorong_maks = 0.008 if shot in (4, 5, 16, 17, 24) else \
        0.02 if shot == 23 else 0.05
    dorong = _dorong_maks*_halus(p)          # push-in halus, lalu tahan
    # ECU manifest/gelang: push kecil, kepala tetap safe zone (audit)
    pos2 = _lerp(pos, target, dorong)
    pos2 = (pos2[0]+0.015*math.sin(t*1.3), pos2[1],
            pos2[2]+0.012*math.sin(t*1.7+1.0))
    bidik(pos2, target, lens=lens, energi=energi)
    isi.data.energy = energi*kedip(5, t, 0.18)
    bpy.context.view_layer.update()

def render_frame(shot, u, path):
    pose_shot(shot, u)
    scene.render.filepath = path
    t0 = _time.time()
    bpy.ops.render.render(write_still=True)
    return _time.time()-t0
def shot_pada(t):
    for i in range(25):
        if t < MULAI[i]+DURASI[i]: return i+1
    return 25

def main_animasi():
    argv = sys.argv[sys.argv.index("--")+1:] if "--" in sys.argv else []
    mode = argv[0] if argv else "contoh"
    out = os.environ.get("FRAMES_OUT", os.path.join(BASE, "frames-ep5"))
    os.makedirs(out, exist_ok=True)
    print("MODE", mode, "RES", scene.render.resolution_x,
          scene.render.resolution_y, "SAMPLES", scene.cycles.samples,
          "KABUT", KABUT_DASAR, "DURASI",
          [round(x, 3) for x in DURASI], "TOTAL_FRAME", TOTAL_FRAME,
          "OUT", out, flush=True)
    if mode == "contoh":
        # 4 adegan kunci: kondektur lentera, tas ketukan,
        # tinta merembes, kereta bergerak penutup
        cd = float(os.environ.get("CONTOH_DUR", "1.5"))
        segmen = [(6, 0.0, cd), (15, 0.0, cd), (16, 0.0, cd),
                  (25, 1.0, cd)]
        n = 0
        for shot, u0, dur in segmen:
            for i in range(int(dur*FPS)):
                path = os.path.join(out, "frame_%04d.png" % n)
                if os.path.isfile(path) and os.path.getsize(path) > 0:
                    print("LEWATI frame", n, "shot", shot, flush=True)
                else:
                    dt = render_frame(shot, u0+i/FPS, path)
                    print("FRAME", n, "shot", shot, "%.2fs" % dt,
                          flush=True)
                n += 1
        print("CONTOH_SELESAI", n, "frame", flush=True)
    elif mode == "full":
        awal = int(argv[1]) if len(argv) > 1 else 0
        akhir = int(argv[2]) if len(argv) > 2 else TOTAL_FRAME
        awal = max(0, awal); akhir = min(TOTAL_FRAME, akhir)
        n = 0; total_waktu = 0.0
        for f in range(awal, akhir):
            t = f/FPS; shot = shot_pada(t)
            path = os.path.join(out, "frame_%04d.png" % f)
            if os.path.isfile(path) and os.path.getsize(path) > 0:
                print("LEWATI frame", f, "shot", shot, flush=True)
                continue
            dt = render_frame(shot, t-MULAI[shot-1], path)
            total_waktu += dt; n += 1
            print("FRAME", f, "shot", shot, "%.2fs" % dt,
                  "rata2 %.2fs" % (total_waktu/n), flush=True)
        print("FULL_SELESAI", awal, akhir, flush=True)
    elif mode == "qa":
        for i, ts in enumerate(argv[1:]):
            t = float(ts); shot = shot_pada(t)
            dt = render_frame(shot, t-MULAI[shot-1],
                              os.path.join(out, "qa_%02d_t%.2f.png"
                                           % (i, t)))
            print("QA", t, "shot", shot, "%.2fs" % dt, flush=True)
        print("QA_SELESAI", flush=True)
    elif mode == "audit":
        # gerbang anti-tembus: 25 adegan x 3 fraksi, temuan harus 0
        for cand in (BASE, os.path.join(BASE, ".."),
                     os.path.join(BASE, "..", "..", "kota-hantu-ep4"),
                     os.path.expanduser("~/workspace/audit-anti-tembus")):
            cand = os.path.abspath(cand)
            if cand not in sys.path: sys.path.insert(0, cand)
        import audit_kota_hantu_ep4 as AKH
        total_temuan = 0
        _shots = [int(x) for x in os.environ.get(
            "AUDIT_SHOTS", "").split(",") if x] or list(range(1, 26))
        for shot in _shots:
            for fraksi in (0.2, 0.55, 0.85):
                pose_shot(shot, DURASI[shot-1]*fraksi)
                temuan = AKH.audit_shot_kh(
                    KARAKTER_SHOT[shot], kamera=cam,
                    label="ep5-shot-%02d-f%.2f" % (shot, fraksi))
                total_temuan += len(temuan)
                for who, msg in temuan:
                    print("TEMUAN", shot, fraksi, who, msg, flush=True)
        print("AUDIT_GERBANG_TOTAL", total_temuan, flush=True)

if MODE_ANIM:
    main_animasi()
