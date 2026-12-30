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

# ===== 5 ISTILAH PATEN, nyata terlihat (bahan() di karakter_v2) =====
# 1 Procedural Noise: skala kecil + bump kuat di batu/lantai/tembok/aspal
# 2 Bump Mapping: ukiran tembok/kayu (skala menengah), serat kain/karung (skala halus 80-100)
# 3 Roughness Map: logam kasar 0.15-0.25 kinclong, kain/karung kasar 0.95 kusam
# 4 Ambient Occlusion: node AO di bahan(), celah parit + bawah kaki gelap
# 5 Directional Shadow: matahari sudut 0.8 derajat di bawah
aspal   =bahan((0.16,0.16,0.17),0.95,7,0.45)
paving  =bahan((0.62,0.58,0.52),0.92,5,0.5)    # lantai paving noise batu kuat
paving2 =bahan((0.55,0.52,0.47),0.92,5,0.5)
beton   =bahan((0.80,0.78,0.74),0.8,6,0.4)
beton2  =bahan((0.64,0.62,0.58),0.85,6,0.45)   # batu parit berbercak
bata    =bahan((0.72,0.34,0.22),0.9,8,0.45)    # tembok bata noise
bata2   =bahan((0.66,0.30,0.20),0.9,8,0.45)
rumput  =bahan((0.35,0.72,0.30),0.95,18,0.3)
rumput2 =bahan((0.28,0.62,0.26),0.95,18,0.3)
kuning  =bahan((0.98,0.78,0.10),0.55,40,0.1)
oranye  =bahan((0.95,0.45,0.08),0.6,40,0.1)
putih   =bahan((0.96,0.96,0.94),0.65,40,0.08)
coklat  =bahan((0.45,0.30,0.18),0.9,9,0.4)     # serat kayu bump
kayu_ukir=bahan((0.58,0.38,0.20),0.88,14,0.5)  # ukiran kayu warung
daun    =bahan((0.20,0.58,0.24),0.9,22,0.3)
biru    =bahan((0.15,0.42,0.85),0.45,35,0.08)
terpal  =bahan((0.10,0.35,0.80),0.7,60,0.25)   # serat kain terpal
baja    =bahan((0.66,0.69,0.73),0.18,18,0.12)  # logam KINCLONG
baja_tua=bahan((0.45,0.47,0.50),0.28,14,0.2)
air     =bahan((0.10,0.55,0.95),0.12,14,0.35)  # air biru bening
air_muda=bahan((0.45,0.80,1.00),0.15,14,0.3)
busa    =bahan((0.92,0.98,1.00),0.4,20,0.2)
pasir_m =bahan((0.85,0.72,0.48),0.98,26,0.4)
kerikil =bahan((0.58,0.55,0.52),0.95,16,0.5)   # batu kerikil noise kuat
adukan_m=bahan((0.52,0.52,0.50),0.55,12,0.35)  # adukan basah agak mengkilap
karung_m=bahan((0.42,0.52,0.44),0.95,90,0.35)  # karung semen: serat kain halus, KUSAM
karung2 =bahan((0.48,0.56,0.46),0.95,90,0.35)
karung_basah=bahan((0.30,0.36,0.32),0.9,80,0.4) # karung kehujanan gelap
gumpal_m=bahan((0.62,0.62,0.58),0.98,20,0.5)   # gumpalan semen keras
tanah_b =bahan((0.55,0.40,0.25),0.95,22,0.35)

# ===== DUNIA KOTA: lahan kosong konstruksi, objek Claude paten =====
# 9 file Claude (paten-claude-kota/) dimuat via dunia_kota.muat():
# scene-clear/kamera/lampu/tanah duplikat di-strip, offset/skala wajar.
# Tanah/jalan/mobil/cone/dompet/karakter = milik proyek (props sederhana).
sys.path.insert(0,BASE)
import dunia_kota as DK
from mathutils import Matrix

# --- tanah kota sendiri (lantai dasar utuh, celah hanya di saluran) ---
kotak('jalan',(0,-4.6,0.0),(36,4.0,0.06),aspal)                 # jalan hitam kota
for x in range(-15,16,2): kotak(f'marka{x}',(x,-4.3,0.045),(1.0,0.14,0.02),putih)
kotak('trotoar',(0,-2.45,0.05),(36,0.5,0.14),beton2)
kotak('lantai_lahan',(0,-0.75,0.0),(15.4,3.1,0.08),tanah_b)      # lahan proyek
for ix in range(-7,8):  # petak paving depan lahan (noise batu, nat AO)
    kotak(f'lantai_paving{ix}',(ix*1.02,-2.02,0.045),(0.96,0.5,0.03),
          paving if ix%2 else paving2)
kotak('tanah_kiri',(-11.2,-0.4,0.0),(7.6,4.6,0.08),tanah_b)
kotak('tanah_kanan',(11.2,-0.4,0.0),(7.6,4.6,0.08),tanah_b)
kotak('tanah_celah_kiri',(-11.0,1.35,0.0),(7.6,1.15,0.08),tanah_b)
kotak('tanah_celah_kanan',(11.0,1.35,0.0),(7.6,1.15,0.08),tanah_b)
kotak('lantai_seberang',(0,2.62,0.0),(36,1.5,0.08),paving2)      # trotoar seberang saluran
kotak('rumput_belakang',(0,5.3,-0.01),(36,3.9,0.08),rumput)
bola('genangan_karung',(0.85,0.55,0.025),air,None,(0.55,-0.45,0.045))    # bekas hujan

# --- 02 gedung ruko latar (fasad menghadap kamera/jalan) ---
DK.muat('02_gedung_kota_ruko.py','gedung_ruko',loc=(0,7.0,-0.15),skala=0.95)
# --- 03 pagar seng keliling lahan; depan tengah dibuka (gerbang lebar
#     menghadap jalan/kamera), papan/plank penghalang saluran dibuang ---
def saring_pagar(ob,dg):
    p=DK.pusat(ob,dg)
    if p.y<-2.8 and abs(p.x)<4.6: return False        # pagar depan tengah+gerbang
    if 2.0<p.x<4.5 and -0.3<p.y<0.7: return False     # tumpukan plank di jalur saluran
    return True
DK.muat('03_pagar_seng_proyek.py','pagar_seng',loc=(0,0.55,0.0),skala=1.22,
        saring=saring_pagar)
# --- 04 drainase U-ditch di tepi belakang lahan, memanjang sumbu X;
#     pipa besi samping dibuang (melayang melintasi lahan) ---
def saring_drainase(ob,dg):
    p=DK.pusat(ob,dg)
    if abs(p.x)>=1.2: return False        # pipa besi samping
    # penutup saluran: sisakan 1 segmen (pusat lokal y=3,0), sisanya
    # dibuka agar air biru terlihat pada trigger drainase
    if ob.name.startswith(('Penutup','KakiTutup','LubangAngkat')) and abs(p.y-3.0)>0.8:
        return False
    return True
DK.muat('04_drainase_u_ditch.py','drainase',loc=(2.37,1.35,0.55),rotz_deg=90,
        saring=saring_drainase)
# riak arus sendiri di permukaan air saluran (bergerak +X di animasi.py)
random.seed(5)
for i in range(90):
    kotak(f'riak{i}',(random.uniform(-7,7),1.35+random.uniform(-0.26,0.26),0.44),
          (random.uniform(0.35,0.9),0.045,0.015),air_muda if i%3 else busa,
          (0,0,rad(random.uniform(-4,4))))
for i in range(26):
    kotak(f'kilau{i}',(random.uniform(-7,7),1.35+random.uniform(-0.24,0.24),0.445),
          (random.uniform(0.15,0.4),0.05,0.012),busa)
# --- 01 karung semen: tumpukan di kiri + karung terbuka aktor di tengah
#     (trigger "semen" close-up; label SEMEN 50 kg terbaca) ---
DK.muat('01_karung_semen.py','karung_tumpuk',loc=(-3.6,0.0,0.02),rotz_deg=6,skala=1.15,
        saring=lambda ob,dg: not ob.name.startswith('Debu'))  # ~1400 butiran debu
def saring_aktor(ob,dg):
    return ob.name.startswith(('Karung_Terbuka','Buka_','Isi_Semen','Tumpahan'))
DK.muat('01_karung_semen.py','karung_aktor',loc=(-0.69,0.24,0.02),rotz_deg=-8,
        skala=1.35,saring=saring_aktor)
# --- 05 molen (drum diputar animasi.py lewat molen_poros) ---
root_molen,objs_molen,ns_molen=DK.muat('05_molen.py','molen',loc=(4.0,-0.85,0.05),
                              rotz_deg=-24,skala=0.95)
bpy.context.view_layer.update()
molen_tilt=bpy.data.objects.new('molen_tilt',None)
bpy.context.scene.collection.objects.link(molen_tilt)
molen_tilt.matrix_world=(root_molen.matrix_world
    @ Matrix.Translation((0,0,1.15)) @ Matrix.Rotation(rad(55),4,'Y'))
molen_poros=sendi('molen_poros',molen_tilt,(0,0,0))
bpy.context.view_layer.update()
for ob in ns_molen['__DRUM_OBJS']:  # snapshot berisi SEMUA objek scene saat itu
    if ob in objs_molen:
        mw=ob.matrix_world.copy()
        ob.parent=molen_poros
        ob.matrix_parent_inverse=Matrix.Identity(4)
        ob.matrix_world=mw  # pertahankan posisi dunia drum di rangka
# --- 06 gerobak dorong isi adukan + sekop ---
DK.muat('06_gerobak_dorong.py','gerobak',loc=(2.7,0.35,0.02),rotz_deg=20)
# --- 09 hebel/bata/pasir berterpal kanan lahan ---
DK.muat('09_hebel_bata_pasir_berterpal.py','hebel_pasir',loc=(5.9,0.5,0.02),
        rotz_deg=-14)
# --- 07 warung kaki lima seberang saluran kanan belakang ---
DK.muat('07_warung_kaki_lima.py','warung',loc=(5.7,3.0,0.02),rotz_deg=-18,skala=0.9)
# --- 08 tiang lampu kota di trotoar, lengan menyorot jalan ---
DK.muat('08_tiang_lampu_kota.py','tiang_lampu_kanan',loc=(6.1,-2.35,0.02),rotz_deg=-90)
DK.muat('08_tiang_lampu_kota.py','tiang_lampu_kiri',loc=(-6.1,-2.35,0.02),rotz_deg=-90)

# --- props proyek: bak adukan, sekop logam, ember, cone, barrier ---
for i,(x,y) in enumerate([(-2.6,-2.25),(-1.15,-2.3),(3.15,-2.28)]):
    lathe(f'ember{i}',[(0,0.17,0.17),(0.30,0.21,0.21)],
          bahan([(0.85,0.25,0.2),(0.15,0.42,0.85),(0.95,0.75,0.15)][i],0.5,40,0.08),
          None,(x,y,0.05))
    lathe(f'ember_isi{i}',[(0,0.18,0.18),(0.05,0.18,0.18)],adukan_m,None,(x,y,0.30))
cones=[]
for i,x in enumerate([-3.6,-2.0,2.0,3.6]):
    c1=lathe(f'cone{i}',[(0,0.22,0.22),(0.55,0.05,0.05)],oranye,None,(x,-2.95,0.03))
    c2=silinder(f'coneputih{i}',(x,-2.95,0.32),0.115,0.12,putih)
    cones.append((c1,c2))
for i,x in enumerate([-3.1,3.1]):  # barrier pengaman tepi saluran
    kotak(f'barrier{i}',(x,0.62,0.55),(2.0,0.08,0.35),oranye)
    kotak(f'barrierputih{i}',(x,0.62,0.55),(2.0,0.09,0.12),putih)
    for dx in (-0.85,0.85): silinder(f'kakibar{i}_{dx}',(x+dx,0.62,0.28),0.045,0.56,baja)
for i,x in enumerate([-6.9,6.9]):  # pohon peneduh sudut seberang
    silinder(f'batang{i}',(x,4.6,0.65),0.13,1.3,coklat)
    bola(f'daun{i}',(0.95,0.95,1.05),daun,None,(x,4.6,1.9))
random.seed(11)
for i in range(16):
    bola(f'semak{i}',(random.uniform(0.28,0.45),)*2+(random.uniform(0.25,0.4),),
         daun,None,(random.choice([random.uniform(-9,-5),random.uniform(5,9)]),
                    random.uniform(2.2,3.2),0.22))

# ===== MOBIL lewat searah jalan +X, roda berputar (spoke terbaca) =====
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
        hub=lathe(f'hub{wx}_{sy}',[(-0.13,0.11,0.11),(0.13,0.11,0.11)],baja,poros,(0,0,0))
        hub.rotation_euler=(rad(90),0,0)
# dompet punchline (tampil shot 15-16 saja)
dompet=[kotak('dompet',(0.18,-1.98,1.08),(0.34,0.09,0.24),bahan((0.42,0.24,0.12),0.85,70,0.3),(rad(-12),0,rad(-18))),
        kotak('dompet_lipatan',(0.18,-2.03,1.08),(0.30,0.03,0.05),kuning,(rad(-12),0,rad(-18)))]

# ===== TOKOH: Penanya / Pekerja / Senior galak =====
dimas=buat_karakter(dict(nama='dimas',kulit=(0.92,0.68,0.50),rambut='belah',penutup='topi_gelap',pakaian='kemeja_hijau',celana=(0.22,0.18,0.14),ekspresi='kaget',tinggi=0.95,gemuk=0.92))
bimo=buat_karakter(dict(nama='bimo',penutup='helm_kuning',pakaian='rompi_neon',warna_kaos=(0.10,0.55,0.55),ekspresi='senyum',gemuk=1.1))
wiryo=buat_karakter(dict(nama='wiryo',kulit=(0.86,0.62,0.45),penutup='helm_putih',pakaian='rompi_oranye',warna_kaos=(0.75,0.76,0.78),kumis=True,jenggot=True,warna_rambut=(0.85,0.85,0.83),ekspresi='marah',tinggi=1.08))
chars={'dimas':dimas,'bimo':bimo,'wiryo':wiryo}
pendukung=[
 (buat_karakter(dict(nama='ibu_warung',kulit=(0.90,0.66,0.48),pakaian='kaos',warna_kaos=(0.85,0.35,0.55),celana=(0.45,0.25,0.5),ekspresi='senyum',tinggi=0.92)),(5.7,2.25,0)),
 (buat_karakter(dict(nama='pekerja2',penutup='helm_kuning',pakaian='rompi_neon',warna_kaos=(0.75,0.35,0.2),ekspresi='senyum')), (4.55,-1.9,-40)),
 (buat_karakter(dict(nama='anak_jalan',kulit=(0.93,0.70,0.52),pakaian='kaos',warna_kaos=(0.98,0.75,0.15),celana=(0.2,0.35,0.7),ekspresi='tertawa',tinggi=0.72,gemuk=0.85)),(-6.3,-2.45,75)),
 (buat_karakter(dict(nama='ibu_sapu',kulit=(0.88,0.64,0.46),pakaian='kaos',warna_kaos=(0.3,0.7,0.6),celana=(0.55,0.4,0.25),ekspresi='senyum',tinggi=0.94)),(-4.2,2.45,-35)),
 (buat_karakter(dict(nama='bapak_seberang',kulit=(0.86,0.62,0.45),pakaian='kaos',warna_kaos=(0.7,0.3,0.25),ekspresi='senyum')),(-2.2,2.5,25)),
]
silinder('gagang_sapu',(-4.5,2.1,0.55),0.025,1.15,coklat,(rad(28),0,rad(18)))
lathe('sapu_lidi',[(0,0.20,0.20),(0.42,0.05,0.05)],bahan((0.75,0.62,0.35),0.95,30,0.3),None,(-4.67,1.9,0.02))

# ===== POSE-TO-POSE tegas tiap shot =====
def pose_custom(k,nama):
    p=pose_berdiri(k); L=k.a_atas+k.a_bawah
    if nama=='tunjuk': return pose_menunjuk(k,s=1,samping=0.3)
    if nama=='tunjuk_bawah':  # menunjuk karung/parit di bawah-depan
        S=k.bahu[1].location; d=Vector((0.35,-0.75,-0.55)).normalized()
        p['lengan'][1]=(S+d*L*0.97,(1,0.4,0.3),'tunjuk'); p['kepala']=(16,0,-12); p['pinggang']=(10,0,-5)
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
    elif nama=='pinggang':
        for s in (-1,1):
            p['lengan'][s]=((s*(k.w+0.14),-0.05,k.torso_h*0.30),(s*1.4,0.7,0),'buka')
        p['pinggang']=(-4,0,0)
    elif nama=='galak':  # senior galak: satu tangan menunjuk lawan, satu di pinggang
        S=k.bahu[1].location; d=Vector((0.25,-0.92,0.28)).normalized()
        p['lengan'][1]=(S+d*L*0.97,(1,0.5,-0.3),'tunjuk')
        p['lengan'][-1]=((-(k.w+0.14),-0.05,k.torso_h*0.30),(-1.4,0.7,0),'buka')
        p['kepala']=(6,0,-16); p['pinggang']=(9,0,-7)
    elif nama=='ngobrol_karung':  # membungkuk ke karung, tangan menyentuh karung
        p['pinggang']=(30,0,6); p['kepala']=(14,0,-10)
        p['kaki']={1:(24,42,-8),-1:(10,30,0)}
        p['lengan'][1]=((k.w+0.05,-0.52,k.torso_h*0.42),(1,0.6,0.2),'buka')
        p['lengan'][-1]=((-k.w-0.12,-0.28,k.torso_h*0.55),(-1,0.6,0),'buka')
    elif nama=='aduk':  # dua tangan menggenggam sekop ke bak adukan
        p['pinggang']=(22,0,-8); p['kepala']=(14,0,10)
        p['lengan'][1]=((0.22,-0.55,k.torso_h*0.55),(1,0.7,0.2),'kepal')
        p['lengan'][-1]=((-0.05,-0.62,k.torso_h*0.30),(-1,0.7,0.2),'kepal')
        p['kaki']={1:(18,22,0),-1:(-12,14,0)}
    elif nama=='hitung':  # menghitung jari di depan dada
        p['lengan'][1]=((0.14,-0.44,k.torso_h*0.88),(1,0.5,-0.2),'tunjuk')
        p['lengan'][-1]=((-0.14,-0.42,k.torso_h*0.72),(-1,0.5,-0.2),'buka')
        p['kepala']=(10,-8,-14); p['pinggang']=(6,0,5)
    elif nama=='tolak':  # dua telapak menolak: jangan dicampur!
        for s in (-1,1):
            S=k.bahu[s].location; d=Vector((s*0.35,-0.9,0.25)).normalized()
            p['lengan'][s]=(S+d*L*0.92,(s,0.6,-0.3),'buka')
        p['kepala']=(2,0,12); p['pinggang']=(-6,0,0)
    elif nama=='dompet':  # mengangkat dompet ke depan wajah
        p['lengan'][1]=((0.30,-0.48,k.torso_h*0.95),(1,0.5,-0.3),'kepal')
        p['lengan'][-1]=((-k.w-0.10,-0.25,k.torso_h*0.4),(-1,0.5,0),'buka')
        p['kepala']=(8,0,-18); p['pinggang']=(5,0,-4)
    elif nama=='lambai':
        S=k.bahu[1].location; d=Vector((0.55,-0.15,1.0)).normalized()
        p['lengan'][1]=(S+d*L*0.95,(1,0.2,-0.6),'buka'); p['kepala']=(0,-9,0)
    elif nama=='jalan': return pose_jalan(k,1.1)
    elif nama=='lari':
        p['pinggang']=(20,0,-5); p['kepala']=(-12,0,5)
        p['kaki']={1:(58,28,-18),-1:(-48,88,25)}
        p['lengan'][1]=((k.w+0.16,-0.42,k.torso_h*0.55),(1,0.8,-0.2),'kepal')
        p['lengan'][-1]=((-k.w-0.16,0.30,k.torso_h*0.45),(-1,0.8,0.2),'kepal')
    elif nama=='lari2':
        p['pinggang']=(22,0,5); p['kepala']=(-12,0,-5)
        p['kaki']={1:(-48,88,25),-1:(58,28,-18)}
        p['lengan'][1]=((k.w+0.16,0.30,k.torso_h*0.45),(1,0.8,0.2),'kepal')
        p['lengan'][-1]=((-k.w-0.16,-0.42,k.torso_h*0.55),(-1,0.8,-0.2),'kepal')
    elif nama=='jatuh':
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
pasang(bpy.data.objects.new('matahari',matahari),rot=(rad(42),rad(-32),0))  # Directional Shadow
cam=bpy.data.cameras.new('kamera'); cam.sensor_fit='HORIZONTAL'
camob=pasang(bpy.data.objects.new('kamera',cam)); sc.camera=camob
sc.render.engine='CYCLES'; sc.cycles.samples=int(os.environ.get('SAMPLES','16')); sc.cycles.use_denoising=True
# material Claude penuh node AO/noise: batasi bounce agar render layak
# (5 istilah tetap terlihat: AO node + directional shadow tidak diubah)
sc.cycles.max_bounces=4; sc.cycles.diffuse_bounces=2; sc.cycles.glossy_bounces=2
sc.cycles.transmission_bounces=2; sc.cycles.transparent_max_bounces=4
sc.cycles.sample_clamp_indirect=3.0
sc.cycles.use_adaptive_sampling=True; sc.cycles.adaptive_threshold=0.05
# node AO material Claude default 16 sampel raytrace -> render ~13 dtk/sampel;
# 2 sampel + denoiser tetap memberi gelap celah/bawah kaki yang terbaca
for _m in bpy.data.materials:
    if _m.use_nodes:
        for _n in _m.node_tree.nodes:
            if _n.type=='AMBIENT_OCCLUSION':
                _n.samples=2
sc.render.resolution_x,sc.render.resolution_y=720,1280; sc.render.resolution_percentage=100
sc.view_settings.view_transform='Standard'
bloom(sc)

def P(x,y,yaw): return (x,y,yaw)
# Dialog berhadapan: yaw tokoh diarahkan ke lawan bicara, mata ke lawan.
SHOTS=[
 dict(framing='wide pembuka kota: Penanya lihat Pekerja ngobrol karung, lahan+pagar+ruko',lens=30,
   pos={'dimas':P(-1.7,-1.7,38),'bimo':P(1.45,-1.15,-55),'wiryo':P(2.3,-1.7,-30)},
   eks={'dimas':'kaget','bimo':'senyum','wiryo':'marah'},
   pose={'dimas':'tunjuk','bimo':'ngobrol_karung','wiryo':'pinggang'},
   cam=(0.25,-7.6,2.9),tgt=(0.25,0.6,1.1)),
 dict(framing='medium Pekerja membungkuk ngobrol karung aktor',lens=48,
   pos={'dimas':P(-1.9,-1.6,42),'bimo':P(1.5,-1.1,-62),'wiryo':P(2.9,-1.5,-35)},
   eks={'dimas':'kaget','bimo':'senyum','wiryo':'marah'},
   pose={'dimas':'kepala','bimo':'ngobrol_karung','wiryo':'silang'},
   cam=(0.7,-5.2,1.8),tgt=(0.7,-0.3,0.95)),
 dict(framing='close-up Penanya kaget, karung di samping',lens=55,
   pos={'dimas':P(-0.9,-1.6,18),'bimo':P(1.5,-1.1,-55),'wiryo':P(-2.6,-1.3,40)},
   eks={'dimas':'kaget','bimo':'senyum','wiryo':'marah'},
   pose={'dimas':'angkat2','bimo':'ngobrol_karung','wiryo':'pinggang'},
   cam=(-0.9,-4.8,1.75),tgt=(-0.5,-0.7,1.2)),
 dict(framing='OTS Penanya ke Senior GALAK menunjuk',lens=46,
   pos={'dimas':P(-1.5,-2.2,25),'bimo':P(1.6,-1.2,-45),'wiryo':P(0.4,-1.35,-18)},
   eks={'dimas':'kaget','bimo':'senyum','wiryo':'marah'},
   pose={'dimas':'mikir','bimo':'pinggang','wiryo':'galak'},
   cam=(-2.6,-4.9,1.9),tgt=(0.3,-0.5,1.25)),
 dict(framing='two-shot Pekerja menunjuk karung menggumpal',lens=48,
   pos={'dimas':P(-1.8,-1.6,35),'bimo':P(1.55,-1.15,-50),'wiryo':P(2.8,-1.6,-32)},
   eks={'dimas':'senyum','bimo':'senyum','wiryo':'marah'},
   pose={'dimas':'silang','bimo':'tunjuk_bawah','wiryo':'galak'},
   cam=(2.6,-5.0,1.8),tgt=(0.8,-0.4,0.95)),
 dict(framing='TRIGGER semen: CLOSE-UP karung terbuka label SEMEN, Senior menolak',lens=44,
   pos={'dimas':P(-1.9,-1.7,35),'bimo':P(2.45,-0.85,-40),'wiryo':P(1.7,-1.75,-28)},
   eks={'dimas':'kaget','bimo':'senyum','wiryo':'marah'},
   pose={'dimas':'angkat2','bimo':'tunjuk_bawah','wiryo':'tolak'},
   cam=(0.15,-4.1,1.25),tgt=(0.55,-0.3,0.7)),
 dict(framing='low angle Penanya bertanya, tumpukan karung belakang',lens=38,
   pos={'dimas':P(-1.2,-1.8,22),'bimo':P(1.6,-1.3,-42),'wiryo':P(0.5,-1.4,-10)},
   eks={'dimas':'kaget','bimo':'senyum','wiryo':'marah'},
   pose={'dimas':'tunjuk','bimo':'mikir','wiryo':'pinggang'},
   cam=(-0.6,-5.4,0.8),tgt=(-0.2,0.2,1.35)),
 dict(framing='TRIGGER drainase: kamera sorot SALURAN U-DITCH air mengalir, Senior menunjuk',lens=36,
   pos={'dimas':P(-2.4,-1.5,45),'bimo':P(2.6,-1.2,-48),'wiryo':P(1.15,-0.95,-25)},
   eks={'dimas':'kaget','bimo':'senyum','wiryo':'marah'},
   pose={'dimas':'angkat2','bimo':'tunjuk_bawah','wiryo':'tunjuk_bawah'},
   cam=(-4.6,-3.4,3.0),tgt=(1.8,1.2,0.1)),
 dict(framing='medium Pekerja di GEROBAK adukan + molen, periksa sebelum campur',lens=46,
   pos={'dimas':P(0.7,-1.95,30),'bimo':P(2.35,-1.35,120),'wiryo':P(-0.6,-1.6,10)},
   eks={'dimas':'senyum','bimo':'senyum','wiryo':'senyum'},
   pose={'dimas':'mikir','bimo':'aduk','wiryo':'pinggang'},
   cam=(1.6,-5.8,2.0),tgt=(1.6,-0.5,0.95)),
 dict(framing='close-up Penanya menghitung jari, tumpukan 8 karung kiri',lens=50,
   pos={'dimas':P(-1.55,-1.6,15),'bimo':P(0.6,-1.5,-25),'wiryo':P(1.9,-1.6,-35)},
   eks={'dimas':'kaget','bimo':'senyum','wiryo':'senyum'},
   pose={'dimas':'hitung','bimo':'tepuk','wiryo':'silang'},
   cam=(-1.7,-5.0,1.8),tgt=(-1.4,-0.6,1.15)),
 dict(framing='high angle Senior menegaskan Rp560.000 melayang',lens=44,
   pos={'dimas':P(-1.7,-1.6,30),'bimo':P(1.75,-1.5,-30),'wiryo':P(0.1,-1.45,0)},
   eks={'dimas':'kaget','bimo':'senyum','wiryo':'marah'},
   pose={'dimas':'kepala','bimo':'angkat2','wiryo':'galak'},
   cam=(0.3,-5.6,3.7),tgt=(0,-0.5,0.95)),
 dict(framing='wide Senior menunjuk tumpukan karung + pasir berterpal',lens=34,
   pos={'dimas':P(-0.6,-1.8,18),'bimo':P(1.4,-1.6,-28),'wiryo':P(-1.9,-1.5,32)},
   eks={'dimas':'senyum','bimo':'senyum','wiryo':'marah'},
   pose={'dimas':'mikir','bimo':'pinggang','wiryo':'tunjuk'},
   cam=(0.0,-7.2,2.7),tgt=(-0.6,0.3,1.05)),
 dict(framing='BERLARI pose-to-pose memeriksa tumpukan karung',lens=42,
   pos={'dimas':P(-0.9,-1.95,88),'bimo':P(1.15,-1.6,92),'wiryo':P(3.0,-1.95,-45)},
   eks={'dimas':'kaget','bimo':'tertawa','wiryo':'marah'},
   pose={'dimas':'lari','bimo':'lari2','wiryo':'galak'},
   cam=(0.7,-6.8,2.0),tgt=(0.7,-0.2,1.1)),
 dict(framing='JATUH menabrak cone dekat karung',lens=44,
   pos={'dimas':P(-0.35,-2.55,55),'bimo':P(1.5,-1.7,-25),'wiryo':P(2.7,-1.9,-35)},
   eks={'dimas':'kaget','bimo':'tertawa','wiryo':'senyum'},
   pose={'dimas':'jatuh','bimo':'tertawa','wiryo':'angkat2'},
   cam=(-0.4,-6.2,1.9),tgt=(0.3,-1.0,0.95),cone_jatuh=True),
 dict(framing='close-up Penanya mengangkat DOMPET mau ngobrol',lens=52,
   pos={'dimas':P(-0.25,-1.55,8),'bimo':P(1.55,-1.35,-32),'wiryo':P(-1.85,-1.45,35)},
   eks={'dimas':'senyum','bimo':'senyum','wiryo':'senyum'},
   pose={'dimas':'dompet','bimo':'mikir','wiryo':'silang'},
   cam=(-0.2,-4.9,1.8),tgt=(0.0,-0.8,1.2),dompet=True),
 dict(framing='wide penutup SEMUA TERTAWA punchline KERJA DULU',lens=34,
   pos={'dimas':P(-1.45,-1.65,16),'bimo':P(0.15,-1.5,0),'wiryo':P(1.65,-1.65,-16)},
   eks={'dimas':'tertawa','bimo':'tertawa','wiryo':'tertawa'},
   pose={'dimas':'dompet','bimo':'tertawa','wiryo':'tepuk'},
   cam=(0.0,-7.0,2.6),tgt=(0,0.2,1.15),dompet=True),
]
outdir=os.path.join(BASE,'stills'); os.makedirs(outdir,exist_ok=True)
only=[int(x) for x in os.environ.get('SHOTS','').split(',') if x]
for idx,sh in enumerate(SHOTS,1):
    if only and idx not in only: continue
    for nm,k in chars.items():
        x,y,yaw=sh['pos'][nm]; k.root.location=(x,y,0.04); k.root.rotation_euler=(0,0,rad(yaw))
        set_ekspresi(k,sh['eks'][nm])
        terapkan_pose(k,pose_custom(k,sh['pose'][nm]))
    for ob in dompet: ob.hide_render=not sh.get('dompet')
    if sh.get('dompet'):
        dx=0.18 if idx==15 else -1.12
        dompet[0].location=(dx,-1.98,1.08); dompet[1].location=(dx,-2.03,1.08)
    c1,c2=cones[1]
    if sh.get('cone_jatuh'):
        c1.location=(-1.25,-2.80,0.20); c1.rotation_euler=(rad(88),0,rad(35))
        c2.location=(-1.13,-2.91,0.20); c2.rotation_euler=(rad(88),0,rad(35))
    else:
        c1.location=(-2.0,-2.95,0.03); c1.rotation_euler=(0,0,0)
        c2.location=(-2.0,-2.95,0.32); c2.rotation_euler=(0,0,0)
    siklus=['lambai','tunjuk','jalan','tepuk','mikir','pinggang','angkat2','silang']
    for j,(k,(x,y,yaw)) in enumerate(pendukung):
        k.root.location=(x,y,0.06); k.root.rotation_euler=(0,0,rad(yaw))
        terapkan_pose(k,pose_custom(k,siklus[(idx+j*2)%len(siklus)]))
    mobil_x=[-6.5,6.8,-7.2,7.0,5.8,-7.0,6.6,-6.8,7.2,-7.4,6.4,-5.6,7.4,-7.0,6.9,-7.6][idx-1]
    mobil_root.location=(mobil_x,-4.3,0.03)
    for poros in roda_mobil: poros.rotation_euler=(0,-mobil_x/0.34,0)
    cam.lens=sh['lens']
    camob.location=sh['cam']
    camob.rotation_euler=(Vector(sh['tgt'])-Vector(sh['cam'])).to_track_quat('-Z','Y').to_euler()
    bpy.context.view_layer.update()
    if audit:
        try:
            temuan=audit.audit_shot(karakter=['dimas_root','bimo_root','wiryo_root'],kamera=camob,
                                    duduk=('dimas_root',) if idx==14 else (),label=f'shot{idx:02d}')
            print(f'AUDIT shot{idx:02d} [{sh["framing"]}]:',temuan if temuan else 'BERSIH')
        except Exception as e: print(f'AUDIT shot{idx:02d} GAGAL',e)
    sc.render.filepath=os.path.join(outdir,f'shot-{idx:02d}.png')
    bpy.ops.render.render(write_still=True)
    print('STILL',idx,sh['framing'],'selesai')
print('SEMUA STILL SELESAI')
