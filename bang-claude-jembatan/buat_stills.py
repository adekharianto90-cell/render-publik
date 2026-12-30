import bpy, bmesh, math, os, sys, random
from mathutils import Vector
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

aspal=bahan((0.16,0.16,0.17),0.95,7,0.45)  # Procedural Noise+Bump aspal kasar terbaca
rumput=bahan((0.35,0.72,0.30),0.95,18,0.3)
rumput2=bahan((0.28,0.62,0.26),0.95,18,0.3)
beton=bahan((0.80,0.78,0.74),0.8,6,0.4)   # noise bercak + bump ukiran beton
beton2=bahan((0.66,0.64,0.60),0.85,6,0.45) # batu/pilar berbercak kasar
kuning=bahan((0.98,0.78,0.10),0.55,40,0.1)
oranye=bahan((0.95,0.45,0.08),0.6,40,0.1)
putih=bahan((0.96,0.96,0.94),0.65,40,0.08)
coklat=bahan((0.45,0.30,0.18),0.9,9,0.4)   # serat kayu bump
daun=bahan((0.20,0.58,0.24),0.9,22,0.3)
biru=bahan((0.15,0.42,0.85),0.45,35,0.08)
baja=bahan((0.62,0.65,0.69),0.22,18,0.12)  # Roughness Map: logam kinclong berbercak
air=bahan((0.10,0.55,0.95),0.12,14,0.35)            # air biru bening, roughness rendah
air_muda=bahan((0.45,0.80,1.00),0.15,14,0.3)
busa=bahan((0.92,0.98,1.00),0.4,20,0.2)
tanah_b=bahan((0.55,0.40,0.25),0.95,22,0.35)

# ===== DUNIA: jalan depan, tebing, SUNGAI di bawah jembatan, tebing jauh, rumah =====
kotak('jalan_depan',(0,-2.2,0.0),(34,5.6,0.06),aspal)
for x in range(-14,15,2): kotak(f'marka{x}',(x,-2.2,0.045),(1.0,0.14,0.02),putih)
kotak('trotoar',(0,0.85,0.05),(34,0.7,0.14),beton2)
# GEOGRAFI BENAR: jembatan menyeberang sumbu X, SUNGAI MELINTANG TEGAK LURUS
# di bawahnya: alur sungai sumbu Y (x -2.9..2.9), arus mengalir ke arah
# kamera/depan (-Y), tegak lurus arah jembatan. Bukan searah jembatan.
kotak('sungai',(0,7.0,-0.28),(5.8,15.0,0.10),air)
for sx in (-1,1):  # tebing/bantaran rumput di kedua sisi alur, memanjang sumbu Y
    kotak(f'tebing_{sx}',(sx*3.45,7.0,-0.18),(1.3,15.0,0.5),rumput if sx<0 else rumput2,(0,rad(-sx*18),0))
    kotak(f'tanah_sisi{sx}',(sx*10.5,7.0,-0.05),(12.8,15.0,0.12),rumput)
random.seed(7)
for i in range(170):  # riak arus DERAS memanjang SEARAH arus (-Y, ke kamera), tegak lurus jembatan
    x=random.uniform(-2.6,2.6); y=random.uniform(0.0,12.5)
    L=random.uniform(0.35,0.9)
    kotak(f'riak{i}',(x,y,-0.215),(0.045,L,0.015),air_muda if i%3 else busa,(0,0,rad(random.uniform(-6,6))))
for i in range(50):  # kilau/busa arus deras permukaan, memanjang searah arus juga
    kotak(f'kilau{i}',(random.uniform(-2.6,2.6),random.uniform(0.0,12.5),-0.21),
          (0.05,random.uniform(0.15,0.4),0.012),busa,(0,0,rad(random.uniform(-8,8))))
def ekor_arus(nama,x,y,panjang=1.15,lebar=0.30):
    # busa ekor arus: V membuka ke hilir (-Y, ke kamera) di belakang penghalang
    for s in (-1,1):
        kotak(f'{nama}_v{s}',(x+s*lebar/2,y-panjang/2,-0.205),(0.05,panjang,0.014),busa,
              (0,0,rad(-s*16)))
    kotak(f'{nama}_busa',(x,y-panjang*0.32,-0.20),(lebar*0.7,panjang*0.55,0.012),busa)
for i,(x,c) in enumerate([(-7.5,(0.92,0.80,0.62)),(-4.9,(0.85,0.72,0.58)),(5.1,(0.90,0.82,0.70)),(8.0,(0.82,0.70,0.60))]):
    kotak(f'rumah{i}',(x,9.3,1.35),(2.8,1.7,2.7),bahan(c,0.9,7,0.35))
    kotak(f'atap{i}',(x,9.3,2.85),(3.2,2.0,0.2),bahan((0.72,0.32,0.20),0.85,30,0.2))
    kotak(f'pintu{i}',(x-0.55,8.4,0.6),(0.6,0.08,1.2),coklat)
    kotak(f'jendela{i}',(x+0.65,8.4,1.25),(0.75,0.08,0.75),biru)
for i,x in enumerate([-9.5,-5.6,5.9,9.8]):
    silinder(f'batang{i}',(x,7.6,0.65),0.13,1.3,coklat)
    bola(f'daun{i}',(0.95,0.95,1.05),daun,None,(x,7.6,1.85))
kotak('bukit_jauh',(0,13.8,0.9),(16,1.6,2.2),rumput2)  # penutup ujung alur sungai jauh
for i,x in enumerate([-4.5,-2.2,0.2,2.4,4.6]):
    bola(f'pohon_jauh{i}',(1.15,1.0,1.25),daun,None,(x,12.9,1.9))
for i,x in enumerate([-6.8,6.9]):  # pohon tebing dekat, sisi frame
    silinder(f'batangD{i}',(x,1.15,0.6),0.12,1.2,coklat)
    bola(f'daunD{i}',(0.85,0.85,0.95),daun,None,(x,1.15,1.7))

# ===== JEMBATAN UTUH melintasi sungai: dek melengkung, girder, pilar, pagar =====
# bentang X -4.5..4.5 di atas sungai (y tengah 4.0), dek z dasar 2.35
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
        if i%2==0:
            objs.append(kotak(f'{mode}_marka{i}',(x,DEK_Y,z+0.175),(0.34,0.13,0.02),putih,rot))
        for sy in (-0.82,0.82):  # dua girder di bawah dek + garis kuning terbaca
            objs.append(kotak(f'{mode}_girder{i}_{sy}',(x,DEK_Y+sy,z-0.42),(seg,0.30,0.62),beton2,rot))
        objs.append(kotak(f'{mode}_strip{i}',(x,DEK_Y-0.99,z-0.42),(seg,0.05,0.16),kuning,rot))
        for sy in (-1.0,1.0):    # pagar: tiang + rel atas/tengah mengikuti lengkung
            objs.append(silinder(f'{mode}_tiang{i}_{sy}',(x,DEK_Y+sy,z+0.42),0.04,0.68,baja))
            objs.append(kotak(f'{mode}_relatas{i}_{sy}',(x,DEK_Y+sy,z+0.78),(seg,0.07,0.08),kuning,rot))
            objs.append(kotak(f'{mode}_reltgh{i}_{sy}',(x,DEK_Y+sy,z+0.45),(seg,0.05,0.06),baja,rot))
    for px in (-2.6,2.6):  # bantalan di atas pilar mengikuti mode
        t=(px+BENTANG/2)/BENTANG
        off=CAMBER*math.sin(math.pi*t) if mode=='lengkung' else 0.0
        objs.append(kotak(f'{mode}_bantalan{px}',(px,DEK_Y,DEK_Z+off-0.82),(0.55,2.0,0.24),beton))
    return objs
jembatan_lengkung=buat_jembatan('lengkung')
jembatan_rata=buat_jembatan('rata')
# pilar tetap: dua kolom + balok melintang, kaki di sungai, busa di pangkal
for px in (-2.6,2.6):
    for sy in (-0.72,0.72):
        silinder(f'pilar{px}_{sy}',(px,DEK_Y+sy,0.55),0.26,1.9,beton)
        silinder(f'busapilar{px}_{sy}',(px,DEK_Y+sy,-0.19),0.36,0.05,busa)
        ekor_arus(f'ekorpilar{px}_{sy}',px,DEK_Y+sy-0.22,1.35,0.42)  # busa memanjang ke hilir -Y
    kotak(f'balokpilar{px}',(px,DEK_Y,1.32),(0.5,2.0,0.34),beton2)
# abutmen + jalan pendekat menurun di kedua ujung
for sx in (-1,1):
    kotak(f'abutmen{sx}',(sx*4.85,DEK_Y,0.85),(0.9,2.5,2.1),beton2)
    kotak(f'pendekat{sx}',(sx*6.6,DEK_Y,1.62),(2.9,2.1,0.18),aspal,(0,rad(sx*16),0))
    kotak(f'pendekatbahu{sx}',(sx*6.6,DEK_Y,1.48),(2.9,2.5,0.16),beton,(0,rad(sx*16),0))
# truk beban di atas dek (mode rata): roda menyentuh aspal dek
truk=[]
TZ=DEK_Z+0.165  # permukaan aspal dek rata
truk.append(kotak('truk_bak',(-0.55,DEK_Y,TZ+0.78),(2.3,1.35,1.05),biru))
truk.append(kotak('truk_kabin',(1.15,DEK_Y,TZ+0.58),(0.95,1.3,0.95),putih))
truk.append(kotak('truk_kaca',(1.42,DEK_Y,TZ+0.78),(0.5,1.1,0.45),bahan((0.35,0.65,0.9),0.2,35,0.05)))
for wx in (-1.35,-0.35,1.15):
    for sy in (-0.62,0.62):
        truk.append(silinder(f'trukroda{wx}_{sy}',(wx,DEK_Y+sy,TZ+0.30),0.30,0.20,bahan((0.08,0.08,0.08),0.9),(math.pi/2,0,0)))
# properti proyek tepi jalan
cones=[]
for i,x in enumerate([-3.6,-2.0,2.0,3.6]):
    c1=lathe(f'cone{i}',[(0,0.22,0.22),(0.55,0.05,0.05)],oranye,None,(x,-3.15,0.03))
    c2=silinder(f'coneputih{i}',(x,-3.15,0.32),0.115,0.12,putih)
    cones.append((c1,c2))
for i,x in enumerate([-3.1,3.1]):
    kotak(f'barrier{i}',(x,0.35,0.55),(2.0,0.08,0.35),oranye)
    kotak(f'barrierputih{i}',(x,0.35,0.55),(2.0,0.09,0.12),putih)
    for dx in (-0.85,0.85): silinder(f'kakibar{i}_{dx}',(x+dx,0.35,0.28),0.045,0.56,baja)
silinder('gulungan',(4.3,-0.9,0.55),0.55,0.5,coklat,(math.pi/2,0,0))
silinder('kabel',(4.3,-0.9,0.55),0.42,0.56,baja,(math.pi/2,0,0))
kotak('papan_proyek',(-4.4,-0.6,0.95),(1.15,0.07,0.8),kuning)
for dx in (-0.45,0.45): silinder(f'kakipapan{dx}',(-4.4+dx,-0.6,0.35),0.04,0.7,baja)

# ===== INSERT CLOSE-UP: label + potongan girder kabel prestress =====
def label_teks(nama,isi,loc,ukuran,mat):
    cu=bpy.data.curves.new(nama,'FONT'); cu.body=isi; cu.size=ukuran
    cu.align_x='CENTER'; cu.align_y='CENTER'; cu.extrude=0.012
    ob=bpy.data.objects.new(nama,cu); cu.materials.append(mat)
    return pasang(ob,loc=loc,rot=(rad(90),0,0))
label_mat=bahan((1.0,0.82,0.05),0.4,40,0.05,emisi=1.4)
# tanpa teks penjelasan (perintah bos): penjelasan lewat dialog/narasi saja
label_camber=[silinder('panah_camber',(0,2.80,2.48),0.035,0.85,kuning),
              lathe('panah_atas',[(0,0.11,0.11),(0.22,0.01,0.01)],kuning,None,(0,2.80,2.90)),
              lathe('panah_bawah',[(0,0.01,0.01),(0.22,0.11,0.11)],kuning,None,(0,2.80,1.86))]
insert_kabel=[]
insert_kabel.append(kotak('potongan_girder',(0,0.45,1.08),(3.5,0.95,0.85),beton))
insert_kabel.append(kotak('jendela_potong',(0,-0.06,1.08),(3.1,0.10,0.58),beton2))
for i,zz in enumerate((0.88,1.08,1.28)):  # kabel baja kinclong terekspos di muka potongan
    insert_kabel.append(silinder(f'kabel_prestress{i}',(0,-0.14,zz),0.05,3.7,baja,(0,rad(90),0)))
    insert_kabel.append(silinder(f'untai{i}',(1.95,-0.14,zz),0.028,0.55,baja,(0,rad(78),0)))
insert_kabel.append(kotak('pelat_angker',(1.82,-0.14,1.08),(0.16,0.22,0.72),baja))
insert_kabel.append(kotak('dongkrak',(2.25,-0.14,1.08),(0.55,0.5,0.5),oranye))
for sx in (-1.3,1.3):
    insert_kabel.append(kotak(f'tumpuan_potong{sx}',(sx,0.45,0.32),(0.5,0.8,0.65),coklat))
label_kabel=[]  # tanpa teks penjelasan

# ===== DUNIA RAMAI: warung, tiang listrik utuh+kabel, pagar, semak, kendaraan =====
# warung kiri depan: dinding, atap, tenda, meja, toples, bangku
kotak('warung_dinding',(-6.3,0.15,1.05),(2.6,0.18,2.1),bahan((0.94,0.78,0.55),0.9,7,0.35))
kotak('warung_samping',(-7.55,-0.75,1.05),(0.18,1.9,2.1),bahan((0.90,0.72,0.50),0.9,7,0.35))
kotak('warung_atap',(-6.3,-0.55,2.35),(3.1,2.3,0.16),bahan((0.72,0.32,0.20),0.85,30,0.2),(rad(10),0,0))
kotak('warung_tenda',(-6.3,-1.55,1.95),(2.9,1.1,0.07),bahan((0.15,0.65,0.45),0.85,40,0.2),(rad(22),0,0))
kotak('warung_meja',(-6.3,-1.05,0.62),(2.3,0.55,0.12),coklat)
for dx in (-1.0,1.0): kotak(f'warung_kaki{dx}',(-6.3+dx,-1.05,0.3),(0.12,0.45,0.6),coklat)
for i,dx in enumerate((-0.85,-0.3,0.3,0.85)):
    silinder(f'toples{i}',(-6.3+dx,-1.05,0.88),0.13,0.36,bahan([(0.95,0.6,0.15),(0.85,0.25,0.2),(0.4,0.8,0.35),(0.95,0.85,0.3)][i],0.35,35,0.05))
    silinder(f'tutup_toples{i}',(-6.3+dx,-1.05,1.09),0.14,0.06,merah if False else oranye)
kotak('warung_bangku',(-6.3,-1.85,0.32),(2.0,0.35,0.09),coklat)
label_teks('label_warung','WARUNG',(-6.3,-1.62,1.72),0.30,label_mat)
# tiang listrik UTUH pangkal-ke-kabel sepanjang jalan + kabel melengkung antar tiang
tiang_x=[-9.0,-4.8,5.2,9.4]
for i,x in enumerate(tiang_x):
    silinder(f'tiang_listrik{i}',(x,0.95,2.6),0.09,5.2,beton2)
    kotak(f'palang_tiang{i}',(x,0.95,4.85),(1.15,0.09,0.09),coklat)
    for dx in (-0.48,0,0.48): silinder(f'isolator{i}_{dx}',(x+dx,0.95,4.98),0.05,0.16,putih)
for a,b in zip(tiang_x,tiang_x[1:]):
    for dx in (-0.48,0,0.48):
        for s in range(8):  # kabel melengkung (sag) antar tiang
            t0,t1=s/8,(s+1)/8
            x0,x1=a+dx+(b-a)*t0,a+dx+(b-a)*t1
            z0=5.05-0.45*math.sin(math.pi*t0); z1=5.05-0.45*math.sin(math.pi*t1)
            mx,mz=(x0+x1)/2,(z0+z1)/2; L=math.hypot(x1-x0,z1-z0)
            kotak(f'kabel_listrik{a}_{dx}_{s}',(mx,0.95,mz),(L,0.03,0.03),bahan((0.1,0.1,0.1),0.7),(0,-math.atan2(z1-z0,x1-x0),0))
# pagar kayu di kedua bantaran sungai (memanjang sumbu Y) + semak + batu sungai
for sx in (-1,1):
    for i,y in enumerate([0.8,1.8,6.4,7.4,8.4,9.4]):
        kotak(f'pagar{sx}_{i}',(sx*3.25,y,0.42),(0.09,0.09,0.85),coklat)
    kotak(f'rel_pagar{sx}',(sx*3.25,1.3,0.68),(0.06,1.6,0.08),coklat)
    kotak(f'rel_pagar2{sx}',(sx*3.25,7.9,0.68),(0.06,3.6,0.08),coklat)
random.seed(11)
for i in range(34):
    x=random.choice([random.uniform(-11,-3.6),random.uniform(3.6,11)])
    y=random.uniform(0.9,9.5)
    bola(f'semak{i}',(random.uniform(0.28,0.5),)*2+(random.uniform(0.25,0.42),),daun,None,(x,y,0.22))
for i in range(16):
    bx,by=random.uniform(-2.4,2.4),random.uniform(0.6,10.5)
    bola(f'batu_sungai{i}',(random.uniform(0.16,0.34),random.uniform(0.14,0.26),0.12),beton2,None,
         (bx,by,-0.16))
    ekor_arus(f'ekorbatu{i}',bx,by-0.18,0.85,0.30)  # busa di hilir batu (-Y)
# kendaraan lewat jalan depan: mobil searah +X, roda berputar searah gerak (spoke terbaca)
mobil=[]; roda_mobil=[]
mobil_root=sendi('mobil_root',None,(0,0,0))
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
        for a in (0,60,120):
            kotak(f'spoke{wx}_{sy}_{a}',(0,0,0),(0.60,0.05,0.09),baja,(0,rad(a),0),parent=poros)
        silinder_hub=lathe(f'hub{wx}_{sy}',[(-0.13,0.11,0.11),(0.13,0.11,0.11)],baja,poros,(0,0,0))
        silinder_hub.rotation_euler=(rad(90),0,0)

dimas=buat_karakter(dict(nama='dimas',kulit=(0.92,0.68,0.50),rambut='belah',penutup='topi_gelap',pakaian='kemeja_hijau',celana=(0.22,0.18,0.14),ekspresi='kaget',tinggi=0.95,gemuk=0.92))
bimo=buat_karakter(dict(nama='bimo',penutup='helm_kuning',pakaian='rompi_neon',warna_kaos=(0.10,0.55,0.55),ekspresi='tertawa',gemuk=1.1))
wiryo=buat_karakter(dict(nama='wiryo',kulit=(0.86,0.62,0.45),penutup='helm_putih',pakaian='rompi_oranye',warna_kaos=(0.75,0.76,0.78),kumis=True,jenggot=True,warna_rambut=(0.85,0.85,0.83),ekspresi='senyum',tinggi=1.08))
chars={'dimas':dimas,'bimo':bimo,'wiryo':wiryo}
# warga pendukung berimprovisasi dengan lingkungan (pakaian/aktivitas berbeda)
pendukung=[
 (buat_karakter(dict(nama='ibu_warung',kulit=(0.90,0.66,0.48),pakaian='kaos',warna_kaos=(0.85,0.35,0.55),celana=(0.45,0.25,0.5),ekspresi='senyum',tinggi=0.92)),(-6.3,-0.45,0)),
 (buat_karakter(dict(nama='bapak_mancing',kulit=(0.84,0.60,0.43),penutup='topi_gelap',pakaian='kaos',warna_kaos=(0.25,0.45,0.75),ekspresi='senyum')), (3.55,1.35,-90)),
 (buat_karakter(dict(nama='anak_jalan',kulit=(0.93,0.70,0.52),pakaian='kaos',warna_kaos=(0.98,0.75,0.15),celana=(0.2,0.35,0.7),ekspresi='tertawa',tinggi=0.72,gemuk=0.85)),(-4.7,-2.7,75)),
 (buat_karakter(dict(nama='ibu_sapu',kulit=(0.88,0.64,0.46),pakaian='kaos',warna_kaos=(0.3,0.7,0.6),celana=(0.55,0.4,0.25),ekspresi='senyum',tinggi=0.94)),(4.75,-0.25,-35)),
 (buat_karakter(dict(nama='bapak_seberang',kulit=(0.86,0.62,0.45),pakaian='kaos',warna_kaos=(0.7,0.3,0.25),ekspresi='senyum')),(-3.7,7.15,90)),
]
# joran pancing + sapu lidi di tangan pendukung
silinder('joran',(2.85,1.35,0.95),0.022,2.0,coklat,(0,rad(52),0))
silinder('senar',(2.05,1.35,1.28),0.006,1.5,putih)
silinder('gagang_sapu',(4.45,-0.62,0.55),0.025,1.15,coklat,(rad(28),0,rad(18)))
lathe('sapu_lidi',[(0,0.20,0.20),(0.42,0.05,0.05)],bahan((0.75,0.62,0.35),0.95,30,0.3),None,(4.28,-0.82,0.02))

# ===== POSE-TO-POSE: tiap shot pose tegas berbeda, tidak ada diam berulang =====
def pose_custom(k,nama):
    p=pose_berdiri(k); L=k.a_atas+k.a_bawah
    if nama=='tunjuk': return pose_menunjuk(k,s=1,samping=0.3)
    if nama=='tunjuk_atas':  # menunjuk jembatan di belakang-atas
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
        for s in (-1,1):
            p['lengan'][s]=((-s*0.16,-k.w-0.16,k.torso_h*0.72),(s,0.6,-0.2),'kepal')
        p['kepala']=(0,0,10); p['pinggang']=(-3,0,0)
    elif nama=='pinggang':  # tangan di pinggang, berwibawa
        for s in (-1,1):
            p['lengan'][s]=((s*(k.w+0.14),-0.05,k.torso_h*0.30),(s*1.4,0.7,0),'buka')
        p['pinggang']=(-4,0,0)
    elif nama=='lambai':
        S=k.bahu[1].location; d=Vector((0.55,-0.15,1.0)).normalized()
        p['lengan'][1]=(S+d*L*0.95,(1,0.2,-0.6),'buka'); p['kepala']=(0,-9,0)
    elif nama=='jalan': return pose_jalan(k,1.1)
    elif nama=='lari':
        # badan condong, langkah panjang, siku tekuk, lengan berlawanan kaki
        p['pinggang']=(20,0,-5); p['kepala']=(-12,0,5)
        p['kaki']={1:(58,28,-18),-1:(-48,88,25)}      # depan menjangkau, belakang menendang
        p['lengan'][1]=((k.w+0.16,-0.42,k.torso_h*0.55),(1,0.8,-0.2),'kepal')   # berlawanan kaki kanan
        p['lengan'][-1]=((-k.w-0.16,0.30,k.torso_h*0.45),(-1,0.8,0.2),'kepal')
    elif nama=='lari2':  # fase berlawanan: kaki/lengan bertukar
        p['pinggang']=(22,0,5); p['kepala']=(-12,0,-5)
        p['kaki']={1:(-48,88,25),-1:(58,28,-18)}
        p['lengan'][1]=((k.w+0.16,0.30,k.torso_h*0.45),(1,0.8,0.2),'kepal')
        p['lengan'][-1]=((-k.w-0.16,-0.42,k.torso_h*0.55),(-1,0.8,-0.2),'kepal')
    elif nama=='jatuh':  # terduduk sesudah menabrak cone: kaki lurus depan, tangan menahan belakang
        p['pinggang']=(-16,0,6); p['kepala']=(-10,8,0)
        p['kaki']={1:(82,8,0),-1:(74,18,0)}
        for s in (-1,1):
            p['lengan'][s]=((s*(k.w+0.20),0.34,k.torso_h*0.05),(s,0.9,0.3),'buka')
    elif nama=='tepuk':
        for s in (-1,1):
            p['lengan'][s]=((s*0.09,-0.46,k.torso_h*0.85),(s,0.4,-0.3),'buka')
        p['kepala']=(0,7,0)
    return p

sc=bpy.context.scene
dunia=bpy.data.worlds.new('dunia'); sc.world=dunia; dunia.use_nodes=True
bg=next(n for n in dunia.node_tree.nodes if n.type=='BACKGROUND')
bg.inputs['Color'].default_value=(0.55,0.75,0.95,1); bg.inputs['Strength'].default_value=0.7
matahari=bpy.data.lights.new('matahari','SUN'); matahari.energy=3.0; matahari.angle=rad(0.8)
pasang(bpy.data.objects.new('matahari',matahari),rot=(rad(42),rad(-32),0))
cam=bpy.data.cameras.new('kamera'); cam.sensor_fit='HORIZONTAL'
camob=pasang(bpy.data.objects.new('kamera',cam)); sc.camera=camob
sc.render.engine='CYCLES'; sc.cycles.samples=int(os.environ.get('SAMPLES','16')); sc.cycles.use_denoising=True
sc.render.resolution_x,sc.render.resolution_y=720,1280; sc.render.resolution_percentage=100
sc.view_settings.view_transform='Standard'
bloom(sc)

def P(x,y,yaw): return (x,y,yaw)
# framing diperbanyak: wide jembatan+sungai, close-up, two-shot samping, OTS,
# profil samping, low angle, belakang tokoh, high angle, wide penutup, lari, jatuh
SHOTS=[
 dict(framing='wide pembuka: jembatan utuh+sungai, tokoh bawah',lens=30,
   pos={'dimas':P(-1.5,-1.6,20),'bimo':P(0.15,-1.4,-12),'wiryo':P(1.55,-1.6,-22)},
   eks={'dimas':'kaget','bimo':'senyum','wiryo':'senyum'},
   pose={'dimas':'tunjuk_atas','bimo':'pinggang','wiryo':'silang'},
   cam=(0.0,-7.5,2.95),tgt=(0,1.5,1.5),g='lengkung',truk=False),
 dict(framing='close-up Dimas kaget, dek jembatan di atas kepala',lens=55,
   pos={'dimas':P(0.0,-1.5,0),'bimo':P(1.7,-1.1,-30),'wiryo':P(-1.7,-1.1,30)},
   eks={'dimas':'kaget','bimo':'senyum','wiryo':'senyum'},
   pose={'dimas':'angkat2','bimo':'mikir','wiryo':'pinggang'},
   cam=(0.0,-4.6,1.75),tgt=(0,-0.9,1.35),g='lengkung',truk=False),
 dict(framing='two-shot samping Bimo tertawa',lens=48,
   pos={'dimas':P(-1.6,-1.5,35),'bimo':P(0.35,-1.4,-8),'wiryo':P(1.8,-1.2,-35)},
   eks={'dimas':'kaget','bimo':'tertawa','wiryo':'senyum'},
   pose={'dimas':'kepala','bimo':'tertawa','wiryo':'lambai'},
   cam=(2.9,-4.9,1.8),tgt=(0.1,-0.8,1.25),g='lengkung',truk=False),
 dict(framing='OTS bahu Dimas ke Pak Wiryo menunjuk camber',lens=46,
   pos={'dimas':P(-1.35,-2.3,18),'bimo':P(1.9,-1.3,-35),'wiryo':P(0.25,-1.2,-6)},
   eks={'dimas':'senyum','bimo':'senyum','wiryo':'senyum'},
   pose={'dimas':'mikir','bimo':'silang','wiryo':'tunjuk_atas'},
   cam=(-2.5,-4.7,1.9),tgt=(0.35,-0.2,1.45),g='lengkung',truk=False),
 dict(framing='TRIGGER sungai+dek: kamera rendah menyorot sungai arus deras di bawah lengkung dek',lens=36,
   pos={'dimas':P(-4.0,-2.7,55),'bimo':P(4.6,-2.2,-55),'wiryo':P(3.35,-1.45,-35)},
   eks={'dimas':'senyum','bimo':'senyum','wiryo':'senyum'},
   pose={'dimas':'tunjuk_atas','bimo':'angkat2','wiryo':'tunjuk_atas'},
   cam=(0.0,-3.4,1.15),tgt=(0,4.2,1.35),g='lengkung',truk=False),
 dict(framing='medium Bimo + gulungan kabel baja depan',lens=50,
   pos={'dimas':P(-1.8,-1.4,30),'bimo':P(1.55,-1.5,-18),'wiryo':P(0.0,-1.2,0)},
   eks={'dimas':'senyum','bimo':'senyum','wiryo':'senyum'},
   pose={'dimas':'silang','bimo':'tunjuk','wiryo':'mikir'},
   cam=(1.4,-5.0,1.7),tgt=(1.15,-0.5,1.2),g='lengkung',truk=False),
 dict(framing='low angle Dimas vs jembatan tinggi',lens=38,
   pos={'dimas':P(0.0,-1.9,0),'bimo':P(-1.8,-1.5,30),'wiryo':P(1.8,-1.5,-30)},
   eks={'dimas':'kaget','bimo':'senyum','wiryo':'senyum'},
   pose={'dimas':'tunjuk_atas','bimo':'pinggang','wiryo':'silang'},
   cam=(0.0,-5.2,0.75),tgt=(0,0.6,1.75),g='lengkung',truk=False),
 dict(framing='belakang tokoh menatap truk di dek rata + sungai',lens=32,
   pos={'dimas':P(-1.6,-1.8,168),'bimo':P(0.1,-1.7,182),'wiryo':P(1.65,-1.8,196)},
   eks={'dimas':'kaget','bimo':'senyum','wiryo':'senyum'},
   pose={'dimas':'angkat2','bimo':'tunjuk_atas','wiryo':'pinggang'},
   cam=(0.0,-8.4,3.3),tgt=(0,1.8,1.6),g='rata',truk=True),
 dict(framing='close-up Dimas sadar',lens=55,
   pos={'dimas':P(0.0,-1.5,0),'bimo':P(1.7,-1.1,-30),'wiryo':P(-1.7,-1.1,30)},
   eks={'dimas':'tertawa','bimo':'senyum','wiryo':'senyum'},
   pose={'dimas':'tepuk','bimo':'lambai','wiryo':'silang'},
   cam=(-0.7,-4.5,1.8),tgt=(0,-0.9,1.3),g='rata',truk=True),
 dict(framing='high angle Pak Wiryo menjelaskan',lens=44,
   pos={'dimas':P(-1.6,-1.6,28),'bimo':P(1.7,-1.5,-28),'wiryo':P(0.1,-1.4,0)},
   eks={'dimas':'senyum','bimo':'senyum','wiryo':'tertawa'},
   pose={'dimas':'mikir','bimo':'tepuk','wiryo':'tunjuk'},
   cam=(0.4,-5.4,3.6),tgt=(0,-0.6,1.05),g='rata',truk=True),
 dict(framing='three-shot tertawa medium-wide',lens=40,
   pos={'dimas':P(-1.55,-1.6,18),'bimo':P(0.1,-1.5,0),'wiryo':P(1.6,-1.6,-18)},
   eks={'dimas':'tertawa','bimo':'tertawa','wiryo':'tertawa'},
   pose={'dimas':'tertawa','bimo':'tertawa','wiryo':'tepuk'},
   cam=(0.0,-6.2,2.2),tgt=(0,-0.2,1.35),g='rata',truk=True),
 dict(framing='wide penutup: jembatan rata+truk+sungai, tokoh depan',lens=30,
   pos={'dimas':P(-1.55,-1.7,14),'bimo':P(0.1,-1.5,0),'wiryo':P(1.6,-1.7,-14)},
   eks={'dimas':'tertawa','bimo':'tertawa','wiryo':'senyum'},
   pose={'dimas':'lambai','bimo':'angkat2','wiryo':'tunjuk_atas'},
   cam=(0.0,-7.6,3.0),tgt=(0,1.5,1.5),g='rata',truk=True),
 dict(framing='BERLARI pose-to-pose menyusuri tepi sungai',lens=42,
   pos={'dimas':P(-0.9,-1.9,88),'bimo':P(1.15,-1.55,92),'wiryo':P(2.9,-1.4,-40)},
   eks={'dimas':'kaget','bimo':'tertawa','wiryo':'senyum'},
   pose={'dimas':'lari','bimo':'lari2','wiryo':'lambai'},
   cam=(0.2,-6.6,2.0),tgt=(0.2,0.2,1.25),g='lengkung',truk=False),
 dict(framing='JATUH menabrak cone (aturan tabrakan)',lens=44,
   pos={'dimas':P(-0.35,-2.55,55),'bimo':P(1.5,-1.7,-25),'wiryo':P(2.7,-1.9,-35)},
   eks={'dimas':'kaget','bimo':'tertawa','wiryo':'senyum'},
   pose={'dimas':'jatuh','bimo':'tertawa','wiryo':'angkat2'},
   cam=(-0.4,-6.0,1.9),tgt=(0.3,-1.0,1.0),g='lengkung',truk=False,cone_jatuh=True),
 dict(framing='CLOSE-UP CAMBER tanpa teks: lengkung dek+girder, sungai bawah',lens=42,
   pos={'dimas':P(-2.3,-1.9,30),'bimo':P(2.5,-1.9,-30),'wiryo':P(0.9,-2.1,-12)},
   eks={'dimas':'kaget','bimo':'senyum','wiryo':'senyum'},
   pose={'dimas':'tunjuk_atas','bimo':'angkat2','wiryo':'tunjuk_atas'},
   cam=(-3.1,-2.2,2.75),tgt=(0.7,3.2,2.25),g='lengkung',truk=False,label_camber=True),
 dict(framing='CLOSE-UP KABEL PRESTRESS potongan girder tanpa teks',lens=44,
   pos={'dimas':P(-2.15,-1.35,32),'bimo':P(2.95,-1.3,-38),'wiryo':P(-3.75,-1.95,45)},
   eks={'dimas':'kaget','bimo':'senyum','wiryo':'senyum'},
   pose={'dimas':'tunjuk','bimo':'pinggang','wiryo':'tunjuk'},
   cam=(0.0,-6.1,1.95),tgt=(0.1,0.25,1.2),g='lengkung',truk=False,insert_kabel=True),
]
outdir=os.path.join(BASE,'stills'); os.makedirs(outdir,exist_ok=True)
only=[int(x) for x in os.environ.get('SHOTS','').split(',') if x]
for idx,sh in enumerate(SHOTS,1):
    if only and idx not in only: continue
    for nm,k in chars.items():
        x,y,yaw=sh['pos'][nm]; k.root.location=(x,y,0.03); k.root.rotation_euler=(0,0,rad(yaw))
        set_ekspresi(k,sh['eks'][nm])
        terapkan_pose(k,pose_custom(k,sh['pose'][nm]))
    for ob in jembatan_lengkung: ob.hide_render=(sh['g']!='lengkung')
    for ob in jembatan_rata: ob.hide_render=(sh['g']!='rata')
    for ob in truk: ob.hide_render=not sh['truk']
    for ob in label_camber: ob.hide_render=not sh.get('label_camber')
    for ob in insert_kabel+label_kabel: ob.hide_render=not sh.get('insert_kabel')
    # cone terguling hanya di shot jatuh, di samping Dimas (tidak menembus badan)
    c1,c2=cones[1]
    if sh.get('cone_jatuh'):
        c1.location=(-1.25,-2.75,0.20); c1.rotation_euler=(rad(88),0,rad(35))
        c2.location=(-1.13,-2.86,0.20); c2.rotation_euler=(rad(88),0,rad(35))
    else:
        c1.location=(-2.0,-3.15,0.03); c1.rotation_euler=(0,0,0)
        c2.location=(-2.0,-3.15,0.32); c2.rotation_euler=(0,0,0)
    # warga pendukung improvisasi: pose berganti tiap shot
    siklus=['lambai','tunjuk','jalan','tepuk','mikir','pinggang','angkat2','silang']
    for j,(k,(x,y,yaw)) in enumerate(pendukung):
        k.root.location=(x,y,0.03); k.root.rotation_euler=(0,0,rad(yaw))
        terapkan_pose(k,pose_custom(k,siklus[(idx+j*2)%len(siklus)]))
    # kendaraan lewat searah jalan (+X), roda berputar searah gerak
    mobil_x=[-6.5,6.8,-7.2,7.0,5.8,-7.0,6.6,-6.8,7.2,-7.4,6.4,-5.6,7.4,-7.0,6.9,-7.6][idx-1]
    mobil_root.location=(mobil_x,-3.55,0.03)
    for poros in roda_mobil: poros.rotation_euler=(0,-mobil_x/0.34,0)
    cam.lens=sh['lens']
    camob.location=sh['cam']
    camob.rotation_euler=(Vector(sh['tgt'])-Vector(sh['cam'])).to_track_quat('-Z','Y').to_euler()
    bpy.context.view_layer.update()
    if audit:
        try:
            temuan=audit.audit_shot(karakter=['dimas_root','bimo_root','wiryo_root'],kamera=camob,label=f'shot{idx:02d}')
            print(f'AUDIT shot{idx:02d} [{sh["framing"]}]:',temuan if temuan else 'BERSIH')
        except Exception as e: print(f'AUDIT shot{idx:02d} GAGAL',e)
    sc.render.filepath=os.path.join(outdir,f'shot-{idx:02d}.png')
    bpy.ops.render.render(write_still=True)
    print('STILL',idx,sh['framing'],'selesai')
print('SEMUA STILL SELESAI')
