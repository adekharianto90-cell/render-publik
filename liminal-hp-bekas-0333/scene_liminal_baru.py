#!/usr/bin/env python3
"""Dunia BARU liminal found footage: musholla/koridor wudhu kosong berulang.
Bukan desa Sei Rotan. blender -b --factory-startup --python scene_liminal_baru.py -- render OUTDIR SAMPLES [shots]
-- audit
"""
import csv, math, os, sys
import bpy
from mathutils import Vector
BASE=os.path.dirname(os.path.abspath(__file__))
for p in (BASE, os.path.join(BASE,"audit"),
          os.path.expanduser("~/workspace/bu-rukmini-es-batu"),
          os.path.expanduser("~/workspace/audit-anti-tembus")):
    sys.path.insert(0,p)
import karakter_tokoh as KT
import audit_anti_tembus as AAT
rad=math.radians
bpy.ops.object.select_all(action='SELECT'); bpy.ops.object.delete()
scene=bpy.context.scene
scene.render.engine='CYCLES'; scene.cycles.samples=6; scene.cycles.use_denoising=True
scene.cycles.max_bounces=2; scene.cycles.diffuse_bounces=1; scene.cycles.glossy_bounces=1
scene.cycles.use_adaptive_sampling=True; scene.cycles.adaptive_threshold=0.08
scene.render.resolution_x,scene.render.resolution_y=540,960
scene.render.resolution_percentage=100
scene.view_settings.view_transform='Standard'; scene.view_settings.look='None'
scene.render.use_freestyle=True  # outline paten
try:
    fs=scene.view_layers[0].freestyle_settings; fs.mode='SCRIPT'
    ls=fs.linesets.active or fs.linesets.new('outline')
    ls.select_silhouette=ls.select_border=True; ls.select_crease=False
    ls.linestyle.color=(0.02,0.02,0.02); ls.linestyle.thickness=1.6
except Exception as e: print('FREESTYLE_GAGAL',e)
w=bpy.data.worlds.new("LiminalBaru"); scene.world=w; w.use_nodes=True
bg=w.node_tree.nodes.get('Background')
bg.inputs[0].default_value=(0.01,0.02,0.04,1); bg.inputs[1].default_value=0.15
cam=bpy.data.objects.new("Kamera",bpy.data.cameras.new("Kamera"))
scene.collection.objects.link(cam); scene.camera=cam
cam.data.clip_start,cam.data.clip_end=0.02,200

def bahan(rgb,rough=0.75):
    # paten render: procedural noise + bump + roughness + AO (KT.bahan)
    return KT.bahan(rgb, kasar=rough)
def emisi(rgb,kuat):
    m=bpy.data.materials.new("emisi"); m.use_nodes=True
    b=m.node_tree.nodes.get('Principled BSDF')
    b.inputs['Base Color'].default_value=(*KT.linear(rgb)[:3],1)
    b.inputs['Emission Color'].default_value=(*KT.linear(rgb)[:3],1)
    b.inputs['Emission Strength'].default_value=kuat; b.inputs['Roughness'].default_value=0.4
    return m
def alpha(rgb,a,em=0.0):
    m=bpy.data.materials.new("alpha"); m.use_nodes=True; m.surface_render_method='DITHERED'
    b=m.node_tree.nodes.get('Principled BSDF')
    b.inputs['Base Color'].default_value=(*KT.linear(rgb)[:3],1)
    b.inputs['Alpha'].default_value=a; b.inputs['Roughness'].default_value=0.9
    if em:
        b.inputs['Emission Color'].default_value=(*KT.linear(rgb)[:3],1)
        b.inputs['Emission Strength'].default_value=em
    return m
def kotak(nama,loc,uk,mat,rot=(0,0,0)):
    bpy.ops.mesh.primitive_cube_add(location=loc,rotation=rot); o=bpy.context.object
    o.name=nama; o.dimensions=uk; bpy.ops.object.transform_apply(location=False,rotation=False,scale=True)
    if mat: o.data.materials.append(mat)
    return o
def sil(nama,loc,r,h,mat,rot=(0,0,0)):
    bpy.ops.mesh.primitive_cylinder_add(radius=r,depth=h,location=loc,rotation=rot)
    o=bpy.context.object; o.name=nama
    if mat: o.data.materials.append(mat)
    return o
def ker(nama,loc,r1,r2,h,mat,rot=(0,0,0)):
    bpy.ops.mesh.primitive_cone_add(radius1=r1,radius2=r2,depth=h,location=loc,rotation=rot)
    o=bpy.context.object; o.name=nama
    if mat: o.data.materials.append(mat)
    return o
def lampu(nama,loc,en,warna=(0.82,0.95,0.88),rad_=0.4):
    o=bpy.data.objects.new(nama,bpy.data.lights.new(nama,'POINT'))
    scene.collection.objects.link(o); o.location=loc; o.data.energy=en
    o.data.color=warna; o.data.shadow_soft_size=rad_; return o
def teks(body,loc,rot,size,mat):
    bpy.ops.object.text_add(location=loc,rotation=rot); o=bpy.context.object
    o.data.body=body; o.data.align_x='CENTER'; o.data.align_y='CENTER'
    o.data.size=size; o.data.extrude=0.003; o.data.materials.append(mat); return o

DINDING=bahan((0.78,0.82,0.74),0.92); DINDING2=bahan((0.62,0.72,0.66),0.92)
UBIN=bahan((0.55,0.68,0.66),0.18); UBIN2=bahan((0.82,0.86,0.80),0.22)
KAYU=bahan((0.4,0.26,0.14),0.85); BESI=bahan((0.35,0.4,0.42),0.35)
MERAH=bahan((0.62,0.08,0.1),0.85); EMAS=bahan((0.85,0.62,0.18),0.5)
PUTIH=bahan((0.95,0.95,0.92),0.85); HITAM=bahan((0.06,0.06,0.08),0.6)
CERMIN=emisi((0.55,0.72,0.75),0.55); NEON=emisi((0.85,1.0,0.92),3.2)
NEON_REDUP=emisi((0.7,0.85,0.78),1.1)

# ===== RUANG SHALAT LIMINAL (y -14..2) =====
kotak("lantai_shalat",(0,-6,-0.03),(12,17,0.06),UBIN2)
for i in range(13): kotak("nat_x",( -6+i,-6,0.002),(0.02,17,0.005),DINDING2)
for i in range(18): kotak("nat_y",(0,-14.5+i,0.002),(12,0.02,0.005),DINDING2)
kotak("dinding_depan",(0,-14.2,2.2),(12,0.25,4.4),DINDING)
kotak("dinding_kiri",(-6,-6,2.2),(0.25,17,4.4),DINDING)
kotak("dinding_kanan",(6,-6,2.2),(0.25,17,4.4),DINDING)
kotak("plafon",(0,-6,4.45),(12,17,0.15),PUTIH)
# mihrab lengkung sederhana + mimbar
kotak("mihrab",(0,-13.95,1.5),(2.2,0.18,3.0),DINDING2)
kotak("mihrab_dalam",(0,-13.82,1.35),(1.6,0.1,2.5),bahan((0.2,0.42,0.38),0.9))
kotak("mimbar",(2.6,-13.2,0.8),(0.9,0.9,1.6),KAYU)
for i in range(3): kotak("tangga_mimbar",(2.6,-12.55+i*0.0,0.18+i*0.28),(0.8,0.5,0.12),KAYU)
# barisan sajadah berulang (liminal repetition)
def sajadah(x,y,angkat=0.0):
    kotak("sajadah",(x,y,0.008),(0.68,1.18,0.012),MERAH)
    kotak("sajadah_bingkai",(x,y,0.016),(0.56,1.04,0.004),EMAS)
    kotak("sajadah_tengah",(x,y,0.02),(0.44,0.9,0.004),bahan((0.45,0.06,0.12),0.85))
    if angkat:
        kotak("sajadah_terangkat",(x,y-0.62,0.16),(0.68,0.5,0.012),MERAH,rot=(rad(-38),0,0))
for r in range(5):
    for c in range(6):
        sajadah(-3.4+c*1.36,-11.6+r*1.75, angkat=1 if (r==0 and c==2) else 0)
# lekuk sajadah kosong (bayangan sujud menekan)
kotak("sajadah_lekuk",(-0.68,-10.0,0.035),(0.5,0.7,0.03),bahan((0.3,0.04,0.08),0.9))
# bayangan sujud tanpa orang: siluet gelap pipih di atas sajadah
BAY=alpha((0.02,0.02,0.04),0.82)
bpy.ops.mesh.primitive_uv_sphere_add(radius=0.34,location=(-0.68,-10.25,0.22))
o=bpy.context.object; o.name="bayangan_badan"; o.scale=(1.0,1.5,0.62); o.data.materials.append(BAY)
bpy.ops.mesh.primitive_uv_sphere_add(radius=0.17,location=(-0.68,-10.85,0.13))
o=bpy.context.object; o.name="bayangan_kepala"; o.scale=(1,1.15,0.7); o.data.materials.append(BAY)
for dx in (-0.3,0.3):
    kotak("bayangan_lengan",(-0.68+dx,-10.7,0.09),(0.13,0.62,0.09),BAY)
# neon plafon berderet + cahaya datar
for i,y in enumerate((-12.5,-9,-5.5,-2,1.0)):
    kotak("neon",(0,y,4.32),(2.6,0.18,0.07),NEON if i%2==0 else NEON_REDUP)
    lampu(f"lampu_neon{i}",(0,y,3.9),65 if i%2==0 else 30)
    ker("air_vol_neon",(0,y,2.6),1.9,0.35,3.2,alpha((0.8,0.95,0.85),0.022,0.12))
# jam dinding berhenti 03:33 di dinding depan
sil("jam_bodi",(3.6,-14.0,3.15),0.42,0.08,HITAM,rot=(rad(90),0,0))
sil("jam_muka",(3.6,-13.95,3.15),0.37,0.03,PUTIH,rot=(rad(90),0,0))
def jarum(sudut_deg,panjang,lebar):
    a=rad(sudut_deg)  # 0=12 searah jarum jam, muka jam bidang XZ
    dx,dz=-math.sin(a),math.cos(a)  # muka jam dilihat dari +y, x terbalik
    kotak("jarum",(3.6+dx*panjang/2,-13.92,3.15+dz*panjang/2),(lebar,0.02,panjang),HITAM,rot=(0,-a,0))
jarum(106.5,0.22,0.04)   # jarum pendek 03:33
jarum(198,0.33,0.028)    # jarum panjang menit 33
sil("jam_pusat",(3.6,-13.92,3.15),0.035,0.03,EMAS,rot=(rad(90),0,0))
for a in range(12):
    kotak("tanda_jam",(3.6+0.3*math.sin(rad(a*30)),-13.92,3.15+0.3*math.cos(rad(a*30))),(0.03,0.02,0.07),HITAM)
# speaker + kabel tercabut
kotak("speaker",(-4.4,-13.9,3.3),(0.55,0.35,0.8),HITAM)
sil("speaker_cone",(-4.4,-13.7,3.35),0.17,0.05,bahan((0.2,0.2,0.22),0.7),rot=(rad(90),0,0))
for i in range(6):
    sil("kabel_cabut",(-4.15+0.05*i,-13.75,2.85-0.16*i),0.018,0.2,HITAM,rot=(rad(12*i),0,rad(8)))
kotak("colokan",(-3.85,-13.7,1.85),(0.09,0.06,0.14),PUTIH)
# papan nama marbot
kotak("papan_marbot",(-5.82,-8,1.8),(0.06,1.5,0.8),PUTIH)
teks("MARBOT\nPAK SALIM",(-5.77,-8,1.8),(rad(90),0,rad(90)),0.22,HITAM)
# pintu-pintu sama berderet dinding kanan
for i in range(5):
    y=-12+i*3.2
    kotak("pintu_sama",(5.82,y,1.1),(0.1,1.05,2.2),bahan((0.35,0.5,0.45),0.8))
    kotak("pintu_kaca",(5.76,y,1.62),(0.04,0.6,0.7),emisi((0.4,0.55,0.55),0.35))
    sil("gagang",(5.72,y+0.38,1.05),0.035,0.06,BESI,rot=(0,rad(90),0))

# ===== KORIDOR WUDHU LIMINAL (x 10.., memanjang y -20..14) =====
CX=12.0
kotak("lantai_wudhu",(CX,-3,-0.03),(4.6,36,0.06),UBIN)
for i in range(37): kotak("nat_wudhu",(CX,-21+i,0.004),(4.6,0.025,0.006),DINDING2)
# genangan memantulkan
GEN=bahan((0.1,0.18,0.2),0.05)
for i,y in enumerate((-16,-10,-4,2,8)):
    g=kotak("genangan",(CX+(-0.5 if i%2 else 0.45),y,0.006),(2.1,1.35,0.006),GEN,rot=(0,0,rad(7*i-12)))
    g.scale=(1,0.72,1)
kotak("dinding_wudhu_kiri",(CX-2.35,-3,2.0),(0.25,36,4.0),DINDING)
kotak("dinding_wudhu_kanan",(CX+2.35,-3,2.0),(0.25,36,4.0),DINDING2)
kotak("plafon_wudhu",(CX,-3,4.05),(4.9,36,0.15),PUTIH)
kotak("ujung_koridor",(CX,-21.2,2.0),(4.9,0.25,4.0),DINDING)
# keran + cermin berulang tak berujung, bak wudhu panjang
for (by,bl) in ((-17.8,6.4),(-11.4,2.0),(-3.6,5.6),(5.5,17)):
    kotak("bak_wudhu",(CX-1.75,by,0.32),(0.85,bl,0.64),UBIN2)
    kotak("air_bak",(CX-1.75,by,0.66),(0.7,bl,0.03),emisi((0.3,0.6,0.68),0.4))
for i in range(12):
    y=-19+i*2.9
    kotak("cermin",(CX-2.18,y,1.85),(0.06,1.5,1.25),CERMIN)
    kotak("bingkai_cermin",(CX-2.2,y,2.52),(0.05,1.58,0.08),BESI)
    sil("keran_pipa",(CX-2.05,y,1.05),0.035,0.5,BESI,rot=(0,rad(90),0))
    sil("keran_mulut",(CX-1.82,y,0.92),0.03,0.28,BESI)
    sil("keran_putar",(CX-2.05,y,1.28),0.07,0.05,EMAS)
    # tetes / aliran tipis
    sil("tetes",(CX-1.82,y,0.72),0.012,0.34,alpha((0.7,0.9,1.0),0.55,0.3))
    kotak("pintu_wudhu",(CX+2.18,y+1.2,1.1),(0.08,1.0,2.2),bahan((0.35,0.5,0.45),0.8))
    kotak("neon_wudhu",(CX,y,3.92),(0.22,1.9,0.07),NEON if i%2==0 else NEON_REDUP)
    if i%2==0:
        lampu(f"lampu_wudhu{i}",(CX,y,3.55),55)
        ker("air_vol_wudhu",(CX,y,2.3),1.35,0.28,3.0,alpha((0.8,0.95,0.85),0.02,0.1))
# sandal basah sendiri
for dx in (-0.14,0.14):
    kotak("sandal_basah",(CX+0.5+dx,-7.5,0.035),(0.13,0.34,0.035),bahan((0.12,0.3,0.55),0.35))
    kotak("sandal_tali",(CX+0.5+dx,-7.58,0.075),(0.1,0.05,0.04),HITAM)
# tangga liminal kembali (ujung koridor)
for i in range(7):
    kotak("tangga",(CX+0.9,13.5+i*0.42,0.14+i*0.24),(1.7,0.44,0.14),UBIN2)
kotak("pintu_atas_tangga",(CX+0.9,16.9,2.6),(1.1,0.12,2.2),bahan((0.35,0.5,0.45),0.8))
lampu("lampu_tangga",(CX,14.5,3.6),50)

# ===== HP bekas di meja ruang kosong pucat (x -12) =====
HX=-12.0
kotak("lantai_hp",(HX,0,-0.03),(7,7,0.06),UBIN2)
kotak("dinding_hp",(HX,-3.2,2.0),(7,0.25,4.0),DINDING)
kotak("meja_hp",(HX,-0.6,0.42),(1.7,1.0,0.08),KAYU)
for dx,dy in ((-0.75,-0.4),(0.75,-0.4),(-0.75,0.4),(0.75,0.4)):
    kotak("kaki_meja",(HX+dx,-0.6+dy,0.2),(0.07,0.07,0.4),KAYU)
kotak("hp_bodi",(HX,-0.6,0.52),(0.42,0.86,0.045),HITAM,rot=(rad(-8),0,rad(6)))
kotak("hp_layar",(HX,-0.6,0.555),(0.37,0.78,0.015),emisi((0.08,0.14,0.2),1.4),rot=(rad(-8),0,rad(6)))
teks("03:33",(HX,-0.48,0.60),(0,0,rad(186)),0.17,emisi((1,1,1),1.2))
teks("1 VIDEO",(HX,-0.82,0.575),(0,0,rad(186)),0.075,emisi((1,0.85,0.4),1.0))
kotak("neon_hp",(HX,-1.5,3.4),(2.2,0.16,0.07),NEON)
lampu("lampu_hp",(HX,-0.8,3.1),55)
# layar HP besar timestamp/baterai/ketukan, area terpisah x=-18
LX=-18.0
kotak("lantai_layar",(LX,0,-0.03),(7,7,0.06),UBIN2)
kotak("dinding_layar",(LX,-3.2,2.0),(7,0.25,4.0),DINDING)
lampu("lampu_layar",(LX,-0.8,3.1),45)
kotak("layar_besar",(LX,-3.02,1.9),(2.05,0.14,3.7),HITAM)
kotak("layar_besar_muka",(LX,-2.94,1.9),(1.86,0.04,3.48),emisi((0.05,0.09,0.13),1.1))
kotak("hp_notch",(LX,-2.91,3.58),(0.55,0.03,0.14),HITAM)
sil("hp_kamera",(LX,-2.90,3.58),0.045,0.03,bahan((0.15,0.25,0.4),0.2),rot=(rad(90),0,0))
kotak("hp_tombol_power",(LX+1.06,-3.02,2.55),(0.05,0.1,0.42),BESI)
kotak("hp_tombol_volume",(LX+1.06,-3.02,3.05),(0.05,0.1,0.6),BESI)
kotak("hp_statusbar",(LX,-2.91,3.42),(1.8,0.02,0.1),emisi((0.12,0.2,0.28),0.8))
for i,zz in enumerate((1.15,1.55,1.95)):
    sil("jari_memegang",(LX-1.04,-2.9,zz),0.1,0.34,bahan((0.82,0.56,0.38),0.75),rot=(rad(90),0,0))
sil("ibu_jari",(LX+1.0,-2.88,1.3),0.11,0.5,bahan((0.82,0.56,0.38),0.75),rot=(rad(78),0,rad(-18)))
teks("03:34",(LX,-2.91,2.55),(rad(90),0,rad(180)),0.55,emisi((1,1,1),1.3))
teks("BATERAI 3%",(LX,-2.91,1.65),(rad(90),0,rad(180)),0.34,emisi((1,0.35,0.3),1.3))
# bayangan jari dari dalam layar
for i,dx in enumerate((-0.35,-0.12,0.12,0.35)):
    sil("jari_dalam_layar",(LX+dx,-2.92,0.75+0.08*(i%2)),0.085,0.62,alpha((0.01,0.01,0.02),0.88))
bpy.ops.mesh.primitive_uv_sphere_add(radius=0.42,location=(LX,-2.92,0.42))
o=bpy.context.object; o.name="telapak_dalam"; o.scale=(1.15,0.25,0.8); o.data.materials.append(alpha((0.01,0.01,0.02),0.88))

# ===== karakter Tokoh 3D =====
def buat(nama,**kw): return KT.buat_karakter(dict(nama=nama,**kw))
marbot=buat("marbot",kulit=(0.82,0.56,0.38),rambut="pendek",warna_rambut=(0.05,0.05,0.06),warna_kaos=(0.92,0.9,0.84),
            celana=(0.16,0.35,0.3),sepatu=(0.1,0.1,0.1),gemuk=0.95,tinggi=0.97,ekspresi="kaget")
cermin_w=buat("cerminwajah",kulit=(0.82,0.56,0.38),rambut="pendek",warna_rambut=(0.05,0.05,0.06),warna_kaos=(0.92,0.9,0.84),
            celana=(0.16,0.35,0.3),sepatu=(0.1,0.1,0.1),gemuk=0.95,tinggi=0.97,ekspresi="senyum")
penonton=buat("penonton",kulit=(0.88,0.62,0.44),rambut="pendek",warna_rambut=(0.08,0.06,0.05),
            warna_kaos=(0.2,0.4,0.7),celana=(0.15,0.15,0.2),sepatu=(0.1,0.1,0.1),
            gemuk=0.98,tinggi=1.0,ekspresi="kaget")
CAST={k.cfg['nama']:k for k in (marbot,cermin_w,penonton)}
# peci marbot + cermin (silinder hitam di kepala, ikut root lewat posisi manual per shot)
def peci(nama):
    o=sil(nama,(0,0,-5),0.24,0.18,HITAM); o.scale.y=1.05; return o
peci_m=peci("peci_marbot"); peci_c=peci("peci_cermin")
senter=ker("senter_hp",(0,0,-5),0.85,0.06,3.0,alpha((1,0.92,0.7),0.03,0.22),rot=(rad(-90),0,0))
lampu_senter=lampu("lampu_senter",(0,0,-5),26,warna=(1,0.92,0.7))

def sembunyi():
    for k in CAST.values():
        for o in [k.root]+list(k.root.children_recursive): o.hide_render=True
        k.root.location=(0,0,-60)
    peci_m.hide_render=peci_c.hide_render=senter.hide_render=lampu_senter.hide_render=True
    peci_m.location=peci_c.location=(0,0,-60)
def tampil(k,x,y,yaw,eks,jongkok=False):
    for o in [k.root]+list(k.root.children_recursive): o.hide_render=False
    k.root.location=(x,y,0); k.root.rotation_euler.z=rad(yaw)
    p=KT.pose_berdiri(k)
    if jongkok: p['duduk_z']=0.42
    KT.terapkan_pose(k,p); KT.set_ekspresi(k,eks)
    bpy.context.view_layer.update()
    # peci di atas kepala (perkiraan tinggi karakter ~1.55)
    pec = peci_m if k is marbot else (peci_c if k is cermin_w else None)
    if pec:
        pec.hide_render=True  # peci dilepas, rambut pendek
def kamera(loc,tgt,lens=24):
    cam.location=loc; d=Vector(tgt)-Vector(loc)
    cam.rotation_euler=d.to_track_quat('-Z','Y').to_euler(); cam.data.lens=lens
    bpy.context.view_layer.update()

SHOTS={
 "01_hp_bekas":((-12,1.15,1.55),(-12,-0.75,0.5),24,[],False),
 "04_musholla_kosong":((0,1.6,1.7),(0,-13,1.1),22,[],False),
 "06_sajadah_bergerak":((1.9,-8.2,1.45),(-0.68,-11.3,0.25),26,[],False),
 "09_speaker_mati":((-2.6,-10.6,1.8),(-4.4,-13.9,3.0),27,[],False),
 "10_jam_berhenti":((1.7,-10.8,1.9),(3.6,-14.0,3.1),30,[],False),
 "12_bayangan_sujud":((1.75,-7.4,1.5),(-0.68,-10.4,0.3),25,[],True),
 "16_tempat_wudhu":((12.7,-1.5,1.65),(11.2,-10,0.9),23,[],False),
 "18_koridor_panjang":((12.55,6.5,1.65),(11.9,-20,1.15),21,[],False),
 "24_wajah_cermin":((13.6,-8.6,1.72),(10.9,-6.6,1.35),19,
   [("marbot",12.35,-4.9,205,"kaget",False),("cerminwajah",10.78,-7.0,118,"senyum",False)],False),
 "27_marbot_menatap":((12.0,-3.1,1.6),(12.0,-5.6,1.25),27,
   [("marbot",12.0,-5.6,180,"kaget",False)],False),
 "35_timestamp_berubah":((-12,1.9,1.85),(-12,-3.0,1.95),25,[],False),
 "39_baterai_turun":((-10.6,1.2,1.7),(-12,-3.0,1.55),27,[],False),
 "41_ketukan_layar":((-12,1.35,1.45),(-12,-3.0,1.15),24,[],False),
 "42_frame_beku":((12.55,-0.5,1.65),(11.4,-14,1.2),22,
   [("cerminwajah",10.72,-13.0,118,"senyum",False)],False),
}
def siapkan(nama):
    loc,tgt,lens,chars,sent=SHOTS[nama]; sembunyi()
    for c in chars: tampil(CAST[c[0]],c[1],c[2],c[3],c[4],c[5])
    if sent:
        senter.hide_render=lampu_senter.hide_render=False
        senter.location=(1.2,-7.9,1.35); lampu_senter.location=(1.5,-7.6,1.45)
    kamera(loc,tgt,lens)
    return [CAST[c[0]].root.name for c in chars]

mode=(sys.argv[sys.argv.index('--')+1] if '--' in sys.argv else 'audit') if __name__=='__main__' else 'impor'
if mode=='audit':
    rows=[]
    for nama in SHOTS:
        roots=siapkan(nama); temuan=AAT.audit_shot(roots,kamera=cam,label=nama)
        rows.append((nama,len(temuan),"; ".join(f"{a}:{b}" for a,b in temuan)))
        print("AUDIT",nama,len(temuan),temuan,flush=True)
    out=os.path.join(BASE,"audit-liminal-baru.csv")
    with open(out,"w",newline="") as f: csv.writer(f).writerows([("shot","temuan","detail")]+rows)
    print("AUDIT_SELESAI",out)
elif mode=='render':
    outdir=sys.argv[sys.argv.index('--')+2]
    if len(sys.argv)>sys.argv.index('--')+3: scene.cycles.samples=int(sys.argv[sys.argv.index('--')+3])
    os.makedirs(outdir,exist_ok=True)
    pilih=sys.argv[sys.argv.index('--')+4].split(',') if len(sys.argv)>sys.argv.index('--')+4 else list(SHOTS)
    for nama in pilih:
        siapkan(nama); scene.render.filepath=os.path.join(outdir,nama+".png")
        bpy.ops.render.render(write_still=True); print("RENDER_OK",nama,flush=True)
    print("RENDER_SELESAI")
