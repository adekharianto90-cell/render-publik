# buat_stills.py — Jembatan Melengkung SET BARU KOTA (16 shot, 720x1280)
# Naskah/dialog/VO/timeline/subtitle/karakter/audit dari video-bang-claude.
# Latar desa DIGANTI dunia kota lahan kosong konstruksi: loader
# dunia_kota.py + file paten Claude paten-claude-kota/ (tidak diubah):
# pagar seng, karung semen, molen, gerobak, hebel/pasir, warung kaki
# lima, tiang lampu kota, drainase U-ditch. Latar belakang BUKAN ruko
# dekat (perintah bos 30 Des): skyline gedung JAUH seberang sungai +
# satu gedung dalam pembangunan + crane, warna redup berkabut supaya
# jembatan/karakter tetap fokus. TIDAK ADA bangunan di lurusan sungai
# (bos 30 Des 17:25): skyline dibelah kiri/kanan koridor sungai
# |x|<4,8 dan sungai diperpanjang bebas sampai horizon y=34.
# Jembatan utuh menyeberang sungai MELINTANG tegak lurus arus deras
# (alur sungai sumbu Y, arus -Y; jembatan sumbu X). Dialog SALING
# BERHADAPAN: badan+kepala+pupil menatap lawan bicara (bukan kamera),
# sesekali kedip tidak serempak. Pengecualian tatap = benda disebut
# dialog (sungai5, truk8, camber15, kabel16, arah lari13). Tanpa teks.
import bpy, bmesh, math, os, sys, random, time
from mathutils import Vector, Matrix
BASE=os.path.dirname(os.path.abspath(__file__))
src=open(os.path.join(BASE,'karakter_v2.py')).read().replace('\nmain()\n','\n')
exec(compile(src,'karakter_v2','exec'),globals())
sys.path.insert(0,os.path.join(BASE,'audit'))
try:
    import audit_anti_tembus as audit
except Exception as e:
    audit=None; print('AUDIT_IMPORT_GAGAL',e)
bersihkan()
def kotak(nama,loc,scale,mat,rot=(0,0,0),parent=None):
    bm=bmesh.new(); bmesh.ops.create_cube(bm,size=1)
    for v in bm.verts: v.co.x*=scale[0]; v.co.y*=scale[1]; v.co.z*=scale[2]
    me=bpy.data.meshes.new(nama); bm.to_mesh(me); bm.free()
    return jadi_objek(nama,me,mat,parent,loc,rot)
def silinder(nama,loc,r,h,mat,rot=(0,0,0)):
    ob=lathe(nama,[(-h/2,r,r),(h/2,r,r)],mat,None,(0,0,0))
    ob.location=loc; ob.rotation_euler=rot; return ob
# 5 ISTILAH PATEN NYATA: 1 Noise bercak batu/lantai/tembok/aspal/beton
# 2 Bump ukiran beton/kayu + serat kain karung/rompi (skala 80-120)
# 3 Roughness baja kasar0.18 KINCLONG, kain/karung 0.85-0.98 KUSAM
# 4 AO node bahan()+Claude: celah drainase/bawah dek/bawah kaki gelap
# 5 Directional Shadow matahari 0,8 derajat. Standard + Bloom lampu.
aspal=bahan((0.16,0.16,0.17),0.95,7,0.45)
paving=bahan((0.62,0.58,0.52),0.92,5,0.5); paving2=bahan((0.55,0.52,0.47),0.92,5,0.5)
beton=bahan((0.80,0.78,0.74),0.8,6,0.4); beton2=bahan((0.64,0.62,0.58),0.85,6,0.45)
rumput=bahan((0.35,0.72,0.30),0.95,18,0.3)
kuning=bahan((0.98,0.78,0.10),0.55,40,0.1); oranye=bahan((0.95,0.45,0.08),0.6,40,0.1)
putih=bahan((0.96,0.96,0.94),0.65,40,0.08); coklat=bahan((0.45,0.30,0.18),0.9,9,0.4)
biru=bahan((0.15,0.42,0.85),0.45,35,0.08); baja=bahan((0.66,0.69,0.73),0.18,18,0.12)
air=bahan((0.10,0.55,0.95),0.12,14,0.35); air_muda=bahan((0.45,0.80,1.00),0.15,14,0.3)
busa=bahan((0.92,0.98,1.00),0.4,20,0.2); tanah_b=bahan((0.55,0.40,0.25),0.95,22,0.35)
kerikil=bahan((0.58,0.55,0.52),0.95,16,0.5)
# TANAH KOTA
kotak('jalan',(0,-4.7,0.0),(36,3.2,0.06),aspal)
for x in range(-15,16,2): kotak(f'marka{x}',(x,-4.7,0.045),(1.0,0.14,0.02),putih)
kotak('trotoar',(0,-2.95,0.05),(36,0.45,0.14),beton2)
kotak('lantai_lahan',(0,-0.9,0.0),(16,2.9,0.08),tanah_b)
for ix in range(-7,8):
    kotak(f'lantai_paving{ix}',(ix*1.02,-2.08,0.045),(0.96,0.42,0.03),paving if ix%2 else paving2)
random.seed(3)
for i in range(46):
    bola(f'kerikil_lahan{i}',(random.uniform(0.05,0.13),random.uniform(0.04,0.1),0.035),
         kerikil,None,(random.choice([random.uniform(-7.5,-3.9),random.uniform(3.9,7.5)]),random.uniform(-2.2,0.45),0.05))
# SUNGAI MELINTANG tegak lurus jembatan, arus deras -Y ke kamera
kotak('sungai',(0,16.7,-0.28),(5.8,34.6,0.10),air)  # bebas ke horizon, tanpa bangunan di lurusannya
for sx in (-1,1):
    kotak(f'turap_{sx}',(sx*3.18,16.7,-0.02),(0.55,34.6,0.75),beton2,(0,rad(-sx*10),0))
    kotak(f'tanah_sisi{sx}',(sx*10.6,16.7,-0.05),(14.2,34.6,0.12),paving2 if sx>0 else tanah_b)
    kotak(f'rumput_tepi{sx}',(sx*3.85,16.7,0.02),(0.8,34.6,0.08),rumput)
for sx in (-1,1): kotak(f'lantai_seberang{sx}',(sx*11.25,11.55,0.0),(13.5,1.5,0.08),paving2)  # celah koridor sungai
random.seed(7)
for i in range(180):
    kotak(f'riak_sungai{i}',(random.uniform(-2.6,2.6),random.uniform(-0.3,24.0),-0.215),
          (0.045,random.uniform(0.4,1.0),0.015),air_muda if i%3 else busa,(0,0,rad(random.uniform(-6,6))))
for i in range(54):
    kotak(f'kilau_sungai{i}',(random.uniform(-2.6,2.6),random.uniform(-0.3,24.0),-0.21),
          (0.05,random.uniform(0.15,0.45),0.012),busa,(0,0,rad(random.uniform(-8,8))))
def ekor_arus(nama,x,y,panjang=1.15,lebar=0.30):
    for s in (-1,1):
        kotak(f'{nama}_v{s}',(x+s*lebar/2,y-panjang/2,-0.205),(0.05,panjang,0.014),busa,(0,0,rad(-s*16)))
    kotak(f'{nama}_busa',(x,y-panjang*0.32,-0.20),(lebar*0.7,panjang*0.55,0.012),busa)
random.seed(11)
for i in range(16):
    bx,by=random.uniform(-2.4,2.4),random.uniform(0.4,10.2)
    bola(f'batu_sungai{i}',(random.uniform(0.16,0.34),random.uniform(0.14,0.26),0.12),kerikil,None,(bx,by,-0.16))
    ekor_arus(f'ekorbatu{i}',bx,by-0.18,0.85,0.30)
# OBJEK CLAUDE PATEN KOTA
sys.path.insert(0,BASE)
import dunia_kota as DK
# SKYLINE KOTA JAUH (pengganti ruko dekat): tanah kota seberang sungai
# + jalan jauh + 3 lapis menara redup berkabut + gedung dibangun + crane.
# 5 istilah: bahan() noise/bump/roughness/AO di tembok+kaca, matahari
# directional shadow scene. Kaca kasar rendah = kinclong, tembok kusam.
for sx in (-1,1): kotak(f'tanah_kota_jauh{sx}',(sx*22.25,20.5,-0.10),(35.5,18,0.12),bahan((0.55,0.60,0.55),0.95,6,0.4))
for sx in (-1,1): kotak(f'jalan_kota_jauh{sx}',(sx*22.25,13.6,0.0),(35.5,2.4,0.06),aspal)  # jalan putus di sungai
for x in range(-36,37,4):
    if abs(x)>=6: kotak(f'marka_jauh{x}',(x,13.6,0.045),(1.6,0.16,0.02),putih)
kaca_jauh=bahan((0.28,0.48,0.70),0.16,20,0.05)
kaca_jauh2=bahan((0.42,0.60,0.78),0.20,20,0.05)
def menara_jauh(nama,x,y,w,d,h,warna,kaca):
    mat=bahan(warna,0.85,4,0.35)
    kotak(nama,(x,y,h/2),(w,d,h),mat)
    kotak(nama+'_parapet',(x,y,h+0.18),(w+0.25,d+0.25,0.36),mat)
    kotak(nama+'_atapbox',(x-w*0.22,y,h+0.75),(w*0.38,d*0.4,0.8),mat)
    z=1.3
    while z<h-0.7:
        kotak(f'{nama}_jendela{z:.1f}',(x,y-d/2-0.02,z),(w*0.84,0.035,0.48),kaca)
        z+=1.25
    for dx in (-w*0.28,0.0,w*0.28):
        kotak(f'{nama}_mullion{dx:.1f}',(x+dx,y-d/2-0.035,h/2),(0.14,0.04,h-1.2),mat)
# lapis belakang (paling jauh, paling redup)
for i,(x,w,h,c) in enumerate([(-24,6,15,(0.64,0.72,0.80)),(-16.5,5,11,(0.72,0.75,0.74)),
        (-9.5,6,17,(0.60,0.70,0.82)),
        (9.5,6,16,(0.62,0.71,0.81)),(16.5,5,10.5,(0.73,0.74,0.71)),(23.5,6.5,14.5,(0.65,0.73,0.80))]):  # celah tengah = lurusan sungai
    menara_jauh(f'skyline_belakang{i}',x,29.0,w,5.0,h,c,kaca_jauh2)
# lapis tengah
for i,(x,w,h,c) in enumerate([(-20,5.5,9,(0.66,0.72,0.78)),(-13,4.5,7,(0.78,0.77,0.71)),
        (-7.6,5,10,(0.63,0.71,0.80)),(7.6,4.5,7.5,(0.74,0.75,0.72)),
        (13.5,5,9.5,(0.65,0.72,0.79)),(23,5.5,8.5,(0.70,0.74,0.74))]):
    menara_jauh(f'skyline_tengah{i}',x,22.5,w,4.5,h,c,kaca_jauh)
# lapis depan-jauh: blok rendah seberang jalan jauh (bukan ruko)
for i,(x,w,h,c) in enumerate([(-17,6,4.2,(0.72,0.74,0.70)),(-8.5,5,3.4,(0.68,0.73,0.77)),
        (8.5,5,3.6,(0.67,0.72,0.78))]):  # tanpa blok tengah di lurusan sungai
    menara_jauh(f'skyline_depan{i}',x,17.5,w,4.0,h,c,kaca_jauh)
# gedung DALAM PEMBANGUNAN + crane (kanan jauh, penanda area konstruksi)
gx,gy=16.5,19.5
for lantai in range(6):
    kotak(f'gedung_bangun_slab{lantai}',(gx,gy,0.4+lantai*1.55),(6.4,4.6,0.32),beton2)
for dx in (-2.9,0.0,2.9):
    for dy in (-2.0,2.0):
        kotak(f'gedung_bangun_kolom{dx}_{dy}',(gx+dx,gy+dy,4.1),(0.42,0.42,8.2),beton)
kotak('gedung_bangun_jaring',(gx,gy-2.35,5.6),(6.4,0.06,2.6),bahan((0.30,0.65,0.35),0.95,60,0.2))
cx,cy=21.5,19.5
for dx in (-0.45,0.45):
    for dy in (-0.45,0.45):
        kotak(f'crane_mast{dx}_{dy}',(cx+dx,cy+dy,6.5),(0.16,0.16,13.0),kuning)
for z in range(1,14,2):
    kotak(f'crane_rung{z}',(cx,cy-0.45,z),(1.05,0.12,0.12),kuning)
    kotak(f'crane_rungb{z}',(cx,cy+0.45,z),(1.05,0.12,0.12),kuning)
kotak('crane_jib',(cx-4.2,cy,13.3),(9.6,0.22,0.35),kuning)
kotak('crane_counterjib',(cx+2.2,cy,13.3),(3.6,0.22,0.35),kuning)
kotak('crane_counterweight',(cx+3.9,cy,12.6),(0.7,0.9,1.2),beton2)
kotak('crane_puncak',(cx,cy,14.3),(0.25,0.25,1.8),kuning)
silinder('crane_kabel',(cx-7.6,cy,10.4),0.03,5.6,baja)
kotak('crane_beban',(cx-7.6,cy,7.4),(1.6,0.9,0.5),beton)
silinder('crane_tali_puncak',(cx-4.2,cy,13.9),0.025,8.6,baja,(0,rad(84),0))
def saring_pagar(ob,dg):
    p=DK.pusat(ob,dg)
    if p.y<-1.0: return False
    if abs(p.x)<3.4: return False
    if 2.0<p.x<4.5 and -0.3<p.y<0.7: return False
    return True
DK.muat('03_pagar_seng_proyek.py','pagar_seng',loc=(0,-1.9,0.0),skala=0.85,saring=saring_pagar)
def saring_drainase(ob,dg):
    p=DK.pusat(ob,dg)
    if abs(p.x)>=1.2: return False
    # sampah daun/kerikil/botol di file paten melayang setinggi pinggang
    # sesudah offset root; penutup saluran menembus jalur tokoh: buang,
    # saluran terbuka penuh, air biru terlihat.
    if ob.name.startswith(('Penutup','KakiTutup','LubangAngkat','Daun','Kerikil',
                           'Botol','TutupBotol','KertasRemas')): return False
    return True
DK.muat('04_drainase_u_ditch.py','drainase',loc=(2.37,-2.62,0.02),rotz_deg=90,saring=saring_drainase)
random.seed(5)
for i in range(80):
    kotak(f'riak_drain{i}',(random.uniform(-7,7),-2.62+random.uniform(-0.24,0.24),0.0),
          (random.uniform(0.35,0.9),0.045,0.015),air_muda if i%3 else busa,(0,0,rad(random.uniform(-4,4))))
DK.muat('01_karung_semen.py','karung_tumpuk',loc=(-3.7,-0.65,0.02),rotz_deg=6,skala=0.8,
        saring=lambda ob,dg: not ob.name.startswith('Debu'))
root_molen,objs_molen,ns_molen=DK.muat('05_molen.py','molen',loc=(3.95,-0.85,0.05),rotz_deg=-24,skala=0.8)
bpy.context.view_layer.update()
molen_tilt=bpy.data.objects.new('molen_tilt',None); bpy.context.scene.collection.objects.link(molen_tilt)
molen_tilt.matrix_world=(root_molen.matrix_world @ Matrix.Translation((0,0,1.15)) @ Matrix.Rotation(rad(55),4,'Y'))
molen_poros=sendi('molen_poros',molen_tilt,(0,0,0)); bpy.context.view_layer.update()
for ob in ns_molen['__DRUM_OBJS']:
    if ob in objs_molen:
        mw=ob.matrix_world.copy(); ob.parent=molen_poros
        ob.matrix_parent_inverse=Matrix.Identity(4); ob.matrix_world=mw
DK.muat('06_gerobak_dorong.py','gerobak',loc=(2.95,0.25,0.02),rotz_deg=20)
DK.muat('09_hebel_bata_pasir_berterpal.py','hebel_pasir',loc=(6.7,-0.7,0.02),rotz_deg=-14)
DK.muat('07_warung_kaki_lima.py','warung',loc=(-7.0,1.6,0.02),rotz_deg=-18,skala=0.9)
DK.muat('08_tiang_lampu_kota.py','tiang_lampu_kanan',loc=(6.1,-2.95,0.02),rotz_deg=-90)
DK.muat('08_tiang_lampu_kota.py','tiang_lampu_kiri',loc=(-6.1,-2.95,0.02),rotz_deg=-90)
# JEMBATAN UTUH
DEK_Z=2.35; DEK_Y=4.0; BENTANG=9.0; CAMBER=0.42
def buat_jembatan(mode):
    objs=[]; N=17
    for i in range(N):
        t=i/(N-1); x=-BENTANG/2+BENTANG*t
        off=CAMBER*math.sin(math.pi*t) if mode=='lengkung' else 0.0
        slope=math.atan(CAMBER*math.pi/BENTANG*math.cos(math.pi*t)) if mode=='lengkung' else 0.0
        rot=(0,-slope,0); seg=BENTANG/(N-1)+0.03; z=DEK_Z+off
        objs.append(kotak(f'{mode}_dek{i}',(x,DEK_Y,z),(seg,2.1,0.20),beton,rot))
        objs.append(kotak(f'{mode}_aspal{i}',(x,DEK_Y,z+0.13),(seg,1.72,0.07),aspal,rot))
        if i%2==0: objs.append(kotak(f'{mode}_marka{i}',(x,DEK_Y,z+0.175),(0.34,0.13,0.02),putih,rot))
        for sy in (-0.82,0.82):
            objs.append(kotak(f'{mode}_girder{i}_{sy}',(x,DEK_Y+sy,z-0.42),(seg,0.30,0.62),beton2,rot))
        objs.append(kotak(f'{mode}_strip{i}',(x,DEK_Y-0.99,z-0.42),(seg,0.05,0.16),kuning,rot))
        for sy in (-1.0,1.0):
            objs.append(silinder(f'{mode}_tiang{i}_{sy}',(x,DEK_Y+sy,z+0.42),0.04,0.68,baja))
            objs.append(kotak(f'{mode}_relatas{i}_{sy}',(x,DEK_Y+sy,z+0.78),(seg,0.07,0.08),kuning,rot))
            objs.append(kotak(f'{mode}_reltgh{i}_{sy}',(x,DEK_Y+sy,z+0.45),(seg,0.05,0.06),baja,rot))
    for px in (-2.6,2.6):
        t=(px+BENTANG/2)/BENTANG; off=CAMBER*math.sin(math.pi*t) if mode=='lengkung' else 0.0
        objs.append(kotak(f'{mode}_bantalan{px}',(px,DEK_Y,DEK_Z+off-0.82),(0.55,2.0,0.24),beton))
    return objs
jembatan_lengkung=buat_jembatan('lengkung'); jembatan_rata=buat_jembatan('rata')
for px in (-2.6,2.6):
    for sy in (-0.72,0.72):
        silinder(f'pilar{px}_{sy}',(px,DEK_Y+sy,0.55),0.26,1.9,beton)
        silinder(f'busapilar{px}_{sy}',(px,DEK_Y+sy,-0.19),0.36,0.05,busa)
        ekor_arus(f'ekorpilar{px}_{sy}',px,DEK_Y+sy-0.22,1.35,0.42)
    kotak(f'balokpilar{px}',(px,DEK_Y,1.32),(0.5,2.0,0.34),beton2)
for sx in (-1,1):
    kotak(f'abutmen{sx}',(sx*4.85,DEK_Y,0.85),(0.9,2.5,2.1),beton2)
    kotak(f'pendekat{sx}',(sx*6.6,DEK_Y,1.62),(2.9,2.1,0.18),aspal,(0,rad(sx*16),0))
    kotak(f'pendekatbahu{sx}',(sx*6.6,DEK_Y,1.48),(2.9,2.5,0.16),beton,(0,rad(sx*16),0))
truk=[]; TZ=DEK_Z+0.165
truk.append(kotak('truk_bak',(-0.55,DEK_Y,TZ+0.78),(2.3,1.35,1.05),biru))
truk.append(kotak('truk_kabin',(1.15,DEK_Y,TZ+0.58),(0.95,1.3,0.95),putih))
truk.append(kotak('truk_kaca',(1.42,DEK_Y,TZ+0.78),(0.5,1.1,0.45),bahan((0.35,0.65,0.9),0.2,35,0.05)))
for wx in (-1.35,-0.35,1.15):
    for sy in (-0.62,0.62):
        truk.append(silinder(f'trukroda{wx}_{sy}',(wx,DEK_Y+sy,TZ+0.30),0.30,0.20,bahan((0.08,0.08,0.08),0.9),(math.pi/2,0,0)))
cones=[]
for i,x in enumerate([-3.6,-2.0,2.0,3.6]):
    cones.append((lathe(f'cone{i}',[(0,0.22,0.22),(0.55,0.05,0.05)],oranye,None,(x,-3.05,0.12)),
                  silinder(f'coneputih{i}',(x,-3.05,0.41),0.115,0.12,putih)))
for i,x in enumerate([-3.1,3.1]):
    kotak(f'barrier{i}',(x,0.35,0.55),(2.0,0.08,0.35),oranye)
    kotak(f'barrierputih{i}',(x,0.35,0.55),(2.0,0.09,0.12),putih)
    for dx in (-0.85,0.85): silinder(f'kakibar{i}_{dx}',(x+dx,0.35,0.28),0.045,0.56,baja)
silinder('gulungan',(-4.35,-2.0,0.55),0.55,0.5,coklat,(math.pi/2,0,0))
silinder('kabel_gulungan',(-4.35,-2.0,0.55),0.42,0.56,baja,(math.pi/2,0,0))
kotak('papan_proyek',(5.65,-2.0,0.95),(1.15,0.07,0.8),kuning)
for dx in (-0.45,0.45): silinder(f'kakipapan{dx}',(5.65+dx,-2.0,0.35),0.04,0.7,baja)
for i,(x,y) in enumerate([(-3.3,-2.25),(3.35,-2.25)]):
    lathe(f'ember{i}',[(0,0.17,0.17),(0.30,0.21,0.21)],bahan([(0.85,0.25,0.2),(0.15,0.42,0.85)][i],0.5,40,0.08),None,(x,y,0.05))
label_camber=[silinder('panah_camber',(0,2.80,2.48),0.035,0.85,kuning),
    lathe('panah_atas',[(0,0.11,0.11),(0.22,0.01,0.01)],kuning,None,(0,2.80,2.90)),
    lathe('panah_bawah',[(0,0.01,0.01),(0.22,0.11,0.11)],kuning,None,(0,2.80,1.86))]
insert_kabel=[kotak('potongan_girder',(0,0.45,1.08),(3.5,0.95,0.85),beton),
    kotak('jendela_potong',(0,-0.06,1.08),(3.1,0.10,0.58),beton2)]
for i,zz in enumerate((0.88,1.08,1.28)):
    insert_kabel.append(silinder(f'kabel_prestress{i}',(0,-0.14,zz),0.05,3.7,baja,(0,rad(90),0)))
    insert_kabel.append(silinder(f'untai{i}',(1.95,-0.14,zz),0.028,0.55,baja,(0,rad(78),0)))
insert_kabel.append(kotak('pelat_angker',(1.82,-0.14,1.08),(0.16,0.22,0.72),baja))
insert_kabel.append(kotak('dongkrak',(2.25,-0.14,1.08),(0.55,0.5,0.5),oranye))
for sx in (-1.3,1.3): insert_kabel.append(kotak(f'tumpuan_potong{sx}',(sx,0.45,0.32),(0.5,0.8,0.65),coklat))
label_kabel=[]
# MOBIL +X roda berputar
mobil=[]; roda_mobil=[]; mobil_root=sendi('mobil_root',None,(0,0,0))
def mkotak(nama,loc,scale,mat,rot=(0,0,0)):
    ob=kotak(nama,loc,scale,mat,rot,parent=mobil_root); mobil.append(ob); return ob
mkotak('mobil_bodi',(0,0,0.62),(2.5,1.15,0.55),bahan((0.85,0.22,0.16),0.3,45,0.05))
mkotak('mobil_kabin',(-0.12,0,1.08),(1.35,1.05,0.5),bahan((0.4,0.7,0.95),0.15,35,0.04))
mkotak('mobil_atap',(-0.12,0,1.37),(1.45,1.12,0.09),bahan((0.85,0.22,0.16),0.3,45,0.05))
mkotak('mobil_lampu',(1.27,-0.34,0.68),(0.06,0.3,0.18),bahan((1.0,0.95,0.7),0.3,40,0.05,emisi=1.6))
mkotak('mobil_lampu2',(1.27,0.34,0.68),(0.06,0.3,0.18),bahan((1.0,0.95,0.7),0.3,40,0.05,emisi=1.6))
for wx in (-0.85,0.85):
    for sy in (-0.58,0.58):
        poros=sendi(f'poros{wx}_{sy}',mobil_root,(wx,sy,0.34)); roda_mobil.append(poros)
        ban=lathe(f'ban{wx}_{sy}',[(-0.11,0.34,0.34),(0.11,0.34,0.34)],bahan((0.07,0.07,0.07),0.9),poros,(0,0,0))
        ban.rotation_euler=(rad(90),0,0)
        for a in (0,60,120): kotak(f'spoke{wx}_{sy}_{a}',(0,0,0),(0.60,0.05,0.09),baja,(0,rad(a),0),parent=poros)
        hub=lathe(f'hub{wx}_{sy}',[(-0.13,0.11,0.11),(0.13,0.11,0.11)],baja,poros,(0,0,0)); hub.rotation_euler=(rad(90),0,0)
# TOKOH + PENDUKUNG RAMAI
dimas=buat_karakter(dict(nama='dimas',kulit=(0.92,0.68,0.50),rambut='belah',penutup='topi_gelap',pakaian='kemeja_hijau',celana=(0.22,0.18,0.14),ekspresi='kaget',tinggi=0.95,gemuk=0.92))
bimo=buat_karakter(dict(nama='bimo',penutup='helm_kuning',pakaian='rompi_neon',warna_kaos=(0.10,0.55,0.55),ekspresi='tertawa',gemuk=1.1))
wiryo=buat_karakter(dict(nama='wiryo',kulit=(0.86,0.62,0.45),penutup='helm_putih',pakaian='rompi_oranye',warna_kaos=(0.75,0.76,0.78),kumis=True,jenggot=True,warna_rambut=(0.85,0.85,0.83),ekspresi='senyum',tinggi=1.08))
chars={'dimas':dimas,'bimo':bimo,'wiryo':wiryo}
pendukung=[
 (buat_karakter(dict(nama='ibu_warung',kulit=(0.90,0.66,0.48),pakaian='kaos',warna_kaos=(0.85,0.35,0.55),celana=(0.45,0.25,0.5),ekspresi='senyum',tinggi=0.92)),(-6.9,0.2,18),0.04,(-1.5,-1.6,1.3)),
 (buat_karakter(dict(nama='pekerja_molen',penutup='helm_kuning',pakaian='rompi_neon',warna_kaos=(0.75,0.35,0.2),ekspresi='senyum')),(4.1,-1.9,144),0.04,(3.95,-0.85,1.1)),
 (buat_karakter(dict(nama='pekerja_gerobak',penutup='helm_kuning',pakaian='rompi_neon',warna_kaos=(0.3,0.5,0.8),ekspresi='senyum')),(1.85,0.15,118),0.04,(2.95,0.25,0.8)),
 (buat_karakter(dict(nama='anak_jalan',kulit=(0.93,0.70,0.52),pakaian='kaos',warna_kaos=(0.98,0.75,0.15),celana=(0.2,0.35,0.7),ekspresi='tertawa',tinggi=0.72,gemuk=0.85)),(-5.9,-2.95,72),0.12,(-2.0,-4.6,0.6)),
 (buat_karakter(dict(nama='ibu_sapu',kulit=(0.88,0.64,0.46),pakaian='kaos',warna_kaos=(0.3,0.7,0.6),celana=(0.55,0.4,0.25),ekspresi='senyum',tinggi=0.94)),(-5.75,-1.5,-32),0.04,(-6.05,-1.9,0.1)),
 (buat_karakter(dict(nama='bapak_mancing',kulit=(0.84,0.60,0.43),penutup='topi_gelap',pakaian='kaos',warna_kaos=(0.25,0.45,0.75),ekspresi='senyum')),(3.6,1.55,-92),0.06,(0.0,2.3,0.0)),
]
silinder('joran',(2.9,1.55,0.95),0.022,2.0,coklat,(0,rad(52),0)); silinder('senar',(2.1,1.55,1.28),0.006,1.5,putih)
silinder('gagang_sapu',(-6.0,-1.85,0.55),0.025,1.15,coklat,(rad(28),0,rad(18)))
lathe('sapu_lidi',[(0,0.20,0.20),(0.42,0.05,0.05)],bahan((0.75,0.62,0.35),0.95,30,0.3),None,(-6.17,-2.05,0.04))
# MATA pupil+kedip
MATA={}
def daftar_mata(k):
    nm=k.cfg['nama']; daftar=[]
    for ob in k.kepala.children_recursive:
        if ob.type=='EMPTY' and ob.name.startswith(nm+'_mata'):
            pupil=next((c for c in ob.children if '_pupil' in c.name),None)
            kilau=next((c for c in ob.children if '_kilau' in c.name),None)
            daftar.append((ob,pupil,kilau,pupil.location.copy() if pupil else None,kilau.location.copy() if kilau else None))
    MATA[nm]=daftar; return daftar
for _k in list(chars.values())+[p[0] for p in pendukung]: daftar_mata(_k)
def reset_mata(k):
    for mata,pupil,kilau,bp,bk in MATA[k.cfg['nama']]:
        mata.scale=(1,1,1)
        if pupil: pupil.location=bp
        if kilau: kilau.location=bk
def kedip(k,frame=None):
    for mata,pupil,kilau,bp,bk in MATA[k.cfg['nama']]:
        mata.scale=(1,1,0.10)
        if frame is not None: mata.keyframe_insert('scale',frame=frame)
def buka_mata(k,frame=None):
    for mata,pupil,kilau,bp,bk in MATA[k.cfg['nama']]:
        mata.scale=(1,1,1)
        if frame is not None: mata.keyframe_insert('scale',frame=frame)
def tatap(k,target,yaw_badan,miring=0.0,frame=None):
    asal=Vector((k.root.location.x,k.root.location.y,k.root.location.z+1.32))
    d=Vector(target)-asal; yaw_mau=math.degrees(math.atan2(d.x,-d.y))
    sisa=(yaw_mau-yaw_badan+180)%360-180; toleh=max(-38.0,min(38.0,sisa))
    horiz=max(0.25,math.hypot(d.x,d.y))
    angguk=max(-16.0,min(18.0,-math.degrees(math.atan2(d.z,horiz))))
    k.kepala.rotation_euler=(rad(angguk),rad(miring),rad(toleh))
    if frame is not None: k.kepala.keyframe_insert('rotation_euler',frame=frame)
    geser_x=max(-1.0,min(1.0,(sisa-toleh)/35.0+toleh/160.0))*0.038
    geser_z=max(-1.0,min(1.0,-angguk/45.0))*0.030
    for mata,pupil,kilau,bp,bk in MATA[k.cfg['nama']]:
        if pupil:
            pupil.location=(bp.x+geser_x,bp.y,bp.z+geser_z)
            if frame is not None: pupil.keyframe_insert('location',frame=frame)
        if kilau:
            kilau.location=(bk.x+geser_x,bk.y,bk.z+geser_z)
            if frame is not None: kilau.keyframe_insert('location',frame=frame)
    return dict(yaw_mau=round(yaw_mau,1),sisa=round(sisa,1),toleh=round(toleh,1),angguk=round(angguk,1))
def pose_custom(k,nama):
    p=pose_berdiri(k); L=k.a_atas+k.a_bawah
    if nama=='tunjuk': return pose_menunjuk(k,s=1,samping=0.3)
    if nama=='tunjuk_atas':
        S=k.bahu[1].location; d=Vector((0.45,0.75,0.85)).normalized()
        p['lengan'][1]=(S+d*L*0.97,(1,0.4,-0.4),'tunjuk'); p['kepala']=(-14,0,-18); p['pinggang']=(-6,0,-6)
    elif nama=='angkat2':
        for s in (-1,1):
            S=k.bahu[s].location; d=Vector((s*0.75,-0.25,0.75)).normalized()
            p['lengan'][s]=(S+d*L*0.95,(s,0.3,-0.5),'buka')
        p['kepala']=(-10,0,0); p['pinggang']=(-8,0,0)
    elif nama=='kepala': return pose_tangan_ke_kepala(k)
    elif nama=='tertawa': return pose_tertawa(k)
    elif nama=='mikir':
        p['lengan'][1]=((0.10,-0.34,k.torso_h+0.28),(1,0.5,-0.3),'kepal')
        p['lengan'][-1]=((-k.w-0.10,-0.30,k.torso_h*0.35),(-1,0.4,0),'buka')
        p['kepala']=(8,9,14); p['pinggang']=(5,0,4)
    elif nama=='silang':
        for s in (-1,1): p['lengan'][s]=((-s*0.16,-k.w-0.16,k.torso_h*0.72),(s,0.6,-0.2),'kepal')
        p['kepala']=(0,0,10); p['pinggang']=(-3,0,0)
    elif nama=='pinggang':
        for s in (-1,1): p['lengan'][s]=((s*(k.w+0.14),-0.05,k.torso_h*0.30),(s*1.4,0.7,0),'buka')
        p['pinggang']=(-4,0,0)
    elif nama=='lambai':
        S=k.bahu[1].location; d=Vector((0.55,-0.15,1.0)).normalized()
        p['lengan'][1]=(S+d*L*0.95,(1,0.2,-0.6),'buka'); p['kepala']=(0,-9,0)
    elif nama=='jalan': return pose_jalan(k,1.1)
    elif nama=='aduk':
        p['pinggang']=(22,0,-8); p['kepala']=(14,0,10)
        p['lengan'][1]=((0.22,-0.55,k.torso_h*0.55),(1,0.7,0.2),'kepal')
        p['lengan'][-1]=((-0.05,-0.62,k.torso_h*0.30),(-1,0.7,0.2),'kepal'); p['kaki']={1:(18,22,0),-1:(-12,14,0)}
    elif nama=='lari':  # badan TEGAK, langkah BESAR
        p['pinggang']=(6,0,-4); p['kepala']=(-3,0,4); p['kaki']={1:(66,20,-12),-1:(-56,92,28)}
        p['lengan'][1]=((k.w+0.16,-0.44,k.torso_h*0.62),(1,0.9,-0.2),'kepal')
        p['lengan'][-1]=((-k.w-0.16,0.32,k.torso_h*0.50),(-1,0.9,0.2),'kepal')
    elif nama=='lari2':
        p['pinggang']=(7,0,4); p['kepala']=(-3,0,-4); p['kaki']={1:(-56,92,28),-1:(66,20,-12)}
        p['lengan'][1]=((k.w+0.16,0.32,k.torso_h*0.50),(1,0.9,0.2),'kepal')
        p['lengan'][-1]=((-k.w-0.16,-0.44,k.torso_h*0.62),(-1,0.9,-0.2),'kepal')
    elif nama=='jatuh':  # FULL TERBARING telentang, bukan terduduk
        p['pinggang']=(-68,0,5); p['kepala']=(20,6,0); p['kaki']={1:(84,6,0),-1:(78,14,0)}
        for s in (-1,1): p['lengan'][s]=((s*(k.w+0.26),0.30,k.torso_h*0.02),(s,0.9,0.3),'buka')
    elif nama=='tepuk':
        for s in (-1,1): p['lengan'][s]=((s*0.09,-0.46,k.torso_h*0.85),(s,0.4,-0.3),'buka')
        p['kepala']=(0,7,0)
    return p
sc=bpy.context.scene; dunia=bpy.data.worlds.new('dunia'); sc.world=dunia; dunia.use_nodes=True
bg=next(n for n in dunia.node_tree.nodes if n.type=='BACKGROUND')
bg.inputs['Color'].default_value=(0.55,0.75,0.95,1); bg.inputs['Strength'].default_value=0.7
matahari=bpy.data.lights.new('matahari','SUN'); matahari.energy=3.0; matahari.angle=rad(0.8)
pasang(bpy.data.objects.new('matahari',matahari),rot=(rad(42),rad(-32),0))
cam=bpy.data.cameras.new('kamera'); cam.sensor_fit='HORIZONTAL'
camob=pasang(bpy.data.objects.new('kamera',cam)); sc.camera=camob
sc.render.engine='CYCLES'; sc.cycles.samples=int(os.environ.get('SAMPLES','16')); sc.cycles.use_denoising=True
sc.cycles.max_bounces=4; sc.cycles.diffuse_bounces=2; sc.cycles.glossy_bounces=2
sc.cycles.transmission_bounces=2; sc.cycles.transparent_max_bounces=4; sc.cycles.sample_clamp_indirect=3.0
sc.cycles.use_adaptive_sampling=True; sc.cycles.adaptive_threshold=0.05
for _m in bpy.data.materials:
    if _m.use_nodes:
        for _n in _m.node_tree.nodes:
            if _n.type=='AMBIENT_OCCLUSION': _n.samples=2
sc.render.resolution_x=int(os.environ.get('RESX','720')); sc.render.resolution_y=int(os.environ.get('RESY','1280'))
sc.render.resolution_percentage=100; sc.view_settings.view_transform='Standard'; bloom(sc)
def P(x,y,yaw): return (x,y,yaw)
SHOTS=[
 dict(framing='wide pembuka kota jembatan+sungai+skyline dialog berhadapan',lens=30,pos={'dimas':P(-1.55,-1.65,72),'bimo':P(0.55,-1.25,-58),'wiryo':P(1.65,-1.7,-74)},eks={'dimas':'kaget','bimo':'senyum','wiryo':'senyum'},pose={'dimas':'tunjuk_atas','bimo':'pinggang','wiryo':'silang'},tatap={'dimas':'wiryo','bimo':'dimas','wiryo':'dimas'},cam=(0.0,-6.9,2.7),tgt=(0,0.6,1.35),g='lengkung',truk=False),
 dict(framing='close-up Dimas kaget berhadapan Wiryo',lens=48,pos={'dimas':P(-0.85,-1.6,64),'bimo':P(2.6,-0.75,-80),'wiryo':P(1.35,-1.55,-68)},eks={'dimas':'kaget','bimo':'senyum','wiryo':'senyum'},pose={'dimas':'angkat2','bimo':'mikir','wiryo':'pinggang'},tatap={'dimas':'wiryo','bimo':'dimas','wiryo':'dimas'},cam=(-0.2,-5.9,1.85),tgt=(0.2,-0.9,1.3),g='lengkung',truk=False),
 dict(framing='two-shot Bimo tertawa ke Dimas Wiryo kedip',lens=48,pos={'dimas':P(-1.35,-1.65,66),'bimo':P(0.9,-1.55,-66),'wiryo':P(2.0,-1.2,-72)},eks={'dimas':'kaget','bimo':'tertawa','wiryo':'senyum'},pose={'dimas':'kepala','bimo':'tertawa','wiryo':'lambai'},tatap={'dimas':'bimo','bimo':'dimas','wiryo':'bimo'},kedip='wiryo',cam=(0.3,-6.1,1.9),tgt=(0.3,-0.8,1.25),g='lengkung',truk=False),
 dict(framing='OTS bahu Dimas ke Wiryo menunjuk camber',lens=46,pos={'dimas':P(-1.7,-1.8,58),'bimo':P(1.95,-1.25,-70),'wiryo':P(0.65,-1.45,-62)},eks={'dimas':'senyum','bimo':'senyum','wiryo':'senyum'},pose={'dimas':'mikir','bimo':'silang','wiryo':'tunjuk_atas'},tatap={'dimas':'wiryo','bimo':'wiryo','wiryo':'dimas'},cam=(-2.7,-5.2,2.0),tgt=(0.4,-0.5,1.3),g='lengkung',truk=False),
 dict(framing='TRIGGER sungai kamera rendah sorot arus deras bawah dek',lens=30,pos={'dimas':P(-1.7,-1.35,138),'bimo':P(1.85,-1.45,-138),'wiryo':P(0.75,-1.0,-122)},eks={'dimas':'senyum','bimo':'senyum','wiryo':'senyum'},pose={'dimas':'tunjuk_atas','bimo':'angkat2','wiryo':'tunjuk_atas'},tatap={'dimas':(0,4.0,0.6),'bimo':(0,4.0,0.6),'wiryo':(0,4.0,1.2)},cam=(0.0,-4.8,1.45),tgt=(0,3.4,1.15),g='lengkung',truk=False),
 dict(framing='medium Bimo berhadapan Dimas gulungan kabel Wiryo kedip',lens=50,pos={'dimas':P(-1.45,-1.65,68),'bimo':P(1.45,-1.6,-70),'wiryo':P(0.0,-1.05,72)},eks={'dimas':'senyum','bimo':'senyum','wiryo':'senyum'},pose={'dimas':'silang','bimo':'tunjuk','wiryo':'mikir'},tatap={'dimas':'bimo','bimo':'dimas','wiryo':'bimo'},kedip='wiryo',cam=(0.0,-5.6,1.8),tgt=(0.2,-0.7,1.2),g='lengkung',truk=False),
 dict(framing='low angle Dimas bertanya ke Wiryo',lens=38,pos={'dimas':P(-0.95,-1.75,66),'bimo':P(2.45,-0.95,-78),'wiryo':P(1.3,-1.6,-68)},eks={'dimas':'kaget','bimo':'senyum','wiryo':'senyum'},pose={'dimas':'tunjuk_atas','bimo':'pinggang','wiryo':'silang'},tatap={'dimas':'wiryo','bimo':'dimas','wiryo':'dimas'},cam=(-0.3,-5.6,0.72),tgt=(0.2,0.3,1.7),g='lengkung',truk=False),
 dict(framing='belakang tokoh menatap truk dek rata+sungai',lens=32,pos={'dimas':P(-1.6,-1.8,168),'bimo':P(0.1,-1.7,182),'wiryo':P(1.65,-1.8,196)},eks={'dimas':'kaget','bimo':'senyum','wiryo':'senyum'},pose={'dimas':'angkat2','bimo':'tunjuk_atas','wiryo':'pinggang'},tatap={'dimas':(0,4.0,3.0),'bimo':(0,4.0,3.0),'wiryo':(0,4.0,3.0)},cam=(0.0,-8.4,3.3),tgt=(0,1.8,1.6),g='rata',truk=True),
 dict(framing='close-up Dimas sadar berhadapan Wiryo',lens=48,pos={'dimas':P(0.85,-1.6,-64),'bimo':P(-2.35,-0.95,80),'wiryo':P(-1.35,-1.55,68)},eks={'dimas':'tertawa','bimo':'senyum','wiryo':'senyum'},pose={'dimas':'tepuk','bimo':'lambai','wiryo':'silang'},tatap={'dimas':'wiryo','bimo':'dimas','wiryo':'dimas'},cam=(0.2,-5.9,1.85),tgt=(-0.2,-0.9,1.3),g='rata',truk=True),
 dict(framing='high angle Wiryo menjelaskan Dimas kedip',lens=44,pos={'dimas':P(-1.35,-1.65,64),'bimo':P(-2.45,-0.95,72),'wiryo':P(0.95,-1.55,-66)},eks={'dimas':'senyum','bimo':'senyum','wiryo':'tertawa'},pose={'dimas':'mikir','bimo':'tepuk','wiryo':'tunjuk'},tatap={'dimas':'wiryo','bimo':'wiryo','wiryo':'dimas'},kedip='dimas',cam=(0.0,-5.8,3.7),tgt=(0,-0.6,1.0),g='rata',truk=True),
 dict(framing='three-shot Bimo bicara Wiryo kedip',lens=40,pos={'dimas':P(-1.95,-1.65,66),'bimo':P(0.15,-1.5,-58),'wiryo':P(1.75,-1.65,-66)},eks={'dimas':'tertawa','bimo':'tertawa','wiryo':'tertawa'},pose={'dimas':'tertawa','bimo':'tertawa','wiryo':'tepuk'},tatap={'dimas':'bimo','bimo':'wiryo','wiryo':'bimo'},kedip='wiryo',cam=(0.0,-6.0,2.1),tgt=(0,-0.5,1.25),g='rata',truk=True),
 dict(framing='wide penutup berhadapan jembatan rata+truk+skyline',lens=30,pos={'dimas':P(-1.6,-1.65,66),'bimo':P(0.0,-1.5,58),'wiryo':P(1.6,-1.65,-66)},eks={'dimas':'tertawa','bimo':'tertawa','wiryo':'senyum'},pose={'dimas':'lambai','bimo':'angkat2','wiryo':'tunjuk_atas'},tatap={'dimas':'wiryo','bimo':'wiryo','wiryo':'dimas'},cam=(0.0,-6.9,2.7),tgt=(0,0.6,1.35),g='rata',truk=True),
 dict(framing='BERLARI badan tegak langkah besar',lens=42,pos={'dimas':P(-0.9,-1.55,90),'bimo':P(0.75,-1.15,90),'wiryo':P(3.05,-1.75,-105)},eks={'dimas':'kaget','bimo':'tertawa','wiryo':'senyum'},pose={'dimas':'lari','bimo':'lari2','wiryo':'lambai'},tatap={'dimas':(5,-1.55,1.3),'bimo':(5,-1.15,1.3),'wiryo':'bimo'},cam=(0.1,-6.6,1.95),tgt=(0.1,-0.5,1.1),g='lengkung',truk=False),
 dict(framing='JATUH FULL TERBARING tertabrak cone di kaki',lens=44,pos={'dimas':P(-0.55,-1.55,62),'bimo':P(1.35,-1.45,-72),'wiryo':P(2.25,-1.1,-80)},eks={'dimas':'kaget','bimo':'tertawa','wiryo':'senyum'},pose={'dimas':'jatuh','bimo':'tertawa','wiryo':'angkat2'},tatap={'dimas':'bimo','bimo':'dimas','wiryo':'dimas'},cam=(0.1,-6.8,2.0),tgt=(0.3,-0.9,0.9),g='lengkung',truk=False,cone_jatuh=True),
 dict(framing='CLOSE-UP CAMBER tanpa teks Bimo kedip',lens=40,pos={'dimas':P(-2.15,-1.55,82),'bimo':P(1.9,-1.1,-80),'wiryo':P(0.55,-1.35,-74)},eks={'dimas':'kaget','bimo':'senyum','wiryo':'senyum'},pose={'dimas':'tunjuk_atas','bimo':'angkat2','wiryo':'tunjuk_atas'},tatap={'dimas':(0,3.0,2.6),'bimo':'wiryo','wiryo':'dimas'},kedip='bimo',cam=(-3.6,-3.9,2.9),tgt=(0.6,2.4,2.0),g='lengkung',truk=False,label_camber=True),
 dict(framing='CLOSE-UP KABEL PRESTRESS tanpa teks',lens=40,pos={'dimas':P(-1.7,-1.35,78),'bimo':P(-2.85,-1.7,65),'wiryo':P(1.95,-1.4,-78)},eks={'dimas':'kaget','bimo':'senyum','wiryo':'senyum'},pose={'dimas':'tunjuk','bimo':'pinggang','wiryo':'tunjuk'},tatap={'dimas':(0,-0.1,1.1),'bimo':(0,-0.1,1.1),'wiryo':'dimas'},cam=(0.0,-7.0,2.05),tgt=(0,-0.2,1.15),g='lengkung',truk=False,insert_kabel=True),
]
outdir=os.path.join(BASE,'stills'); os.makedirs(outdir,exist_ok=True)
only=[int(x) for x in os.environ.get('SHOTS','').split(',') if x]
for idx,sh in enumerate(SHOTS,1):
    if only and idx not in only: continue
    for nm,k in chars.items():
        x,y,yaw=sh['pos'][nm]; k.root.location=(x,y,0.04); k.root.rotation_euler=(0,0,rad(yaw))
        set_ekspresi(k,sh['eks'][nm]); reset_mata(k)
        p=pose_custom(k,sh['pose'][nm]); terapkan_pose(k,p)
        t=sh['tatap'][nm]
        target=(sh['pos'][t][0],sh['pos'][t][1],1.32) if isinstance(t,str) else t
        print(f"TATAP shot{idx:02d} {nm} -> {t} {tatap(k,target,yaw,miring=p['kepala'][1])}")
        if sh.get('kedip')==nm: kedip(k); print(f"KEDIP shot{idx:02d} {nm}")
    for ob in jembatan_lengkung: ob.hide_render=(sh['g']!='lengkung')
    for ob in jembatan_rata: ob.hide_render=(sh['g']!='rata')
    for ob in truk: ob.hide_render=not sh['truk']
    for ob in label_camber: ob.hide_render=not sh.get('label_camber')
    for ob in insert_kabel+label_kabel: ob.hide_render=not sh.get('insert_kabel')
    c1,c2=cones[1]
    if sh.get('cone_jatuh'):
        c1.location=(-0.12,-2.02,0.20); c1.rotation_euler=(rad(88),0,rad(35))
        c2.location=(0.0,-2.13,0.20); c2.rotation_euler=(rad(88),0,rad(35))
    else:
        c1.location=(-2.0,-3.05,0.12); c1.rotation_euler=(0,0,0)
        c2.location=(-2.0,-3.05,0.41); c2.rotation_euler=(0,0,0)
    siklus=['lambai','tunjuk','jalan','tepuk','mikir','pinggang','angkat2','silang']
    for j,(k,(x,y,yaw),z,titik) in enumerate(pendukung):
        k.root.location=(x,y,z); k.root.rotation_euler=(0,0,rad(yaw)); reset_mata(k)
        p=pose_custom(k,'aduk' if k.cfg['nama'].startswith('pekerja') and (idx+j)%2==0 else siklus[(idx+j*2)%len(siklus)])
        terapkan_pose(k,p); tatap(k,titik,yaw,miring=p['kepala'][1])
    mobil_x=[-5.4,6.8,-7.2,7.0,5.8,-7.0,6.6,5.6,7.2,-7.4,6.4,-5.2,7.4,-7.0,6.9,-7.6][idx-1]
    mobil_root.location=(mobil_x,-4.55,0.03)
    for poros in roda_mobil: poros.rotation_euler=(0,-mobil_x/0.34,0)
    cam.lens=sh['lens']; camob.location=sh['cam']
    camob.rotation_euler=(Vector(sh['tgt'])-Vector(sh['cam'])).to_track_quat('-Z','Y').to_euler()
    bpy.context.view_layer.update()
    if audit:
        try:
            temuan=audit.audit_shot(karakter=['dimas_root','bimo_root','wiryo_root'],kamera=camob,
                                    duduk=('dimas_root',) if idx==14 else (),label=f'shot{idx:02d}')
            print(f'AUDIT shot{idx:02d} [{sh["framing"]}]:',temuan if temuan else 'BERSIH')
        except Exception as e: print(f'AUDIT shot{idx:02d} GAGAL',e)
    if os.environ.get('SKIP_RENDER'): continue
    _t0=time.time(); sc.render.filepath=os.path.join(outdir,f'shot-{idx:02d}.png')
    bpy.ops.render.render(write_still=True)
    print(f'STILL {idx} {sh["framing"]} selesai {time.time()-_t0:.1f}dtk',flush=True)
print('SEMUA STILL SELESAI')
