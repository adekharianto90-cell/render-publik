# buat_stills.py — Warung Bu Sri: dunia kota warung kaki lima + still 22 shot
# Adaptasi pipeline video-semen-bicara (folder semen tidak disentuh).
# Set utama: 07_warung_kaki_lima Claude paten (loader dunia_kota strip
# trotoar/aspal/tembok duplikat). Latar: 02 ruko + skyline jauh sendiri,
# TANPA sungai. Jalan hitam depan, mobil lewat roda berputar.
# Tokoh SEMUA dari preset ruang Tokoh 3D kita (rakit-tokoh-claude-v6):
# Bu Sri=Ibu pasar (hijab oranye #f28c28, daster hijau #2f9e5b, rok
# panjang; geometri khimar Claude v6 diporting persis: bukaan wajah
# elips+lis tepi+mantel menutup leher/pundak/kerah/dada, mulut bersih),
# Udin=Remaja (belah, hoodie abu #777777), pendukung=Kurir/Si usil/
# Anak skate/Anak SD. Mulut rongga lubang+lidah karakter_v2.
# 5 istilah paten nyata: Procedural Noise (paving/aspal/tembok),
# Bump Mapping (ukiran kayu/serat kain spanduk+hijab), Roughness Map
# (panci/wajan logam kinclong vs kain kusam), Ambient Occlusion
# (node AO celah/bawah kaki), Directional Shadow (matahari 0,8 deg).
# Palette Standard + Emissive Bloom lampu warung.
# + COATING (clearcoat, perintah bos 30 Des): lapisan kinclong di atas
# permukaan bercat/logam/kaca/plastik/cangkang telur/mobil — kain,
# hijab, kulit, kayu, tanah TIDAK dicoating (tetap kusam sesuai
# Roughness Map). + LIGHTING 3 titik: matahari directional (bayangan
# utama) + fill area dingin dari depan-kiri + rim dari belakang-atas
# (tanpa bayangan) + lampu praktis warung; 5 istilah tetap utuh.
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
def silinder(nama,loc,r,h,mat,rot=(0,0,0),parent=None):
    ob=lathe(nama,[(-h/2,r,r),(h/2,r,r)],mat,parent,(0,0,0))
    ob.location=loc; ob.rotation_euler=rot; return ob

aspal   =bahan((0.15,0.15,0.16),0.95,7,0.45)
paving  =bahan((0.66,0.60,0.52),0.92,5,0.5)
paving2 =bahan((0.58,0.53,0.46),0.92,5,0.5)
beton   =bahan((0.80,0.78,0.74),0.8,6,0.4)
beton2  =bahan((0.62,0.60,0.56),0.85,6,0.45)
rumput  =bahan((0.35,0.72,0.30),0.95,18,0.3)
putih   =bahan((0.96,0.96,0.94),0.65,40,0.08)
kuning  =bahan((0.98,0.78,0.10),0.55,40,0.1)
coklat  =bahan((0.45,0.30,0.18),0.9,9,0.4)
kayu_ukir=bahan((0.58,0.38,0.20),0.88,14,0.5)
daun    =bahan((0.20,0.58,0.24),0.9,22,0.3)
daun2   =bahan((0.28,0.66,0.28),0.9,22,0.3)
baja    =bahan((0.68,0.71,0.75),0.16,18,0.12)   # logam KINCLONG
telur_m =bahan((0.93,0.80,0.62),0.55,55,0.12)   # cangkang telur aktor
telur2  =bahan((0.88,0.72,0.52),0.6,55,0.12)
kuning_telur=bahan((0.99,0.62,0.06),0.35,40,0.06,emisi=0.15)
putih_telur=bahan((0.99,0.97,0.90),0.45,45,0.08)
merah   =bahan((0.85,0.22,0.18),0.6,50,0.1)
hijab_m =bahan((0.95,0.55,0.16),0.95,95,0.3)    # oranye Ibu pasar Tokoh 3D, serat kain KUSAM
rok_m   =bahan((0.54,0.35,0.20),0.95,85,0.3)    # rok panjang coklat kusam
uap_m   =bahan((0.82,0.88,0.95),0.95,30,0.05,ao=False)

sys.path.insert(0,BASE)
import dunia_kota as DK

# ===== TANAH KOTA: trotoar paving + jalan hitam (tanpa sungai) =====
kotak('jalan',(0,-4.7,0.0),(40,3.6,0.06),aspal)
for x in range(-17,18,2): kotak(f'marka{x}',(x,-4.7,0.045),(1.0,0.14,0.02),putih)
kotak('lantai_dasar_paving',(0,-0.1,-0.02),(20,5.6,0.05),beton2)
kotak('trotoar_bibir',(0,-2.78,0.05),(40,0.35,0.16),beton2)
for ix in range(-9,10):
    for iy in range(5):
        kotak(f'lantai_paving{ix}_{iy}',(ix*1.02,-2.05+iy*1.02,0.03),(1.0,1.0,0.06),
              paving if (ix+iy)%2 else paving2)
kotak('lantai_belakang',(0,3.6,0.0),(40,3.4,0.06),paving2)
kotak('rumput_belakang',(0,6.2,-0.01),(40,2.2,0.06),rumput)

# ===== SET UTAMA: warung kaki lima Claude paten =====
def _saring_warung(ob,dg):
    p=DK.pusat(ob,dg)
    return not (p.x>0.95 and p.y<-0.35)  # meja+bangku kanan: Bu Sri berdiri di sana
DK.muat('07_warung_kaki_lima.py','warung',loc=(0,0.55,0.06),skala=1.45,saring=_saring_warung)
# latar ruko + tiang lampu trotoar
DK.muat('02_gedung_kota_ruko.py','gedung_ruko',loc=(0,7.6,-0.1),skala=0.95)
DK.muat('08_tiang_lampu_kota.py','tiang_lampu_kanan',loc=(5.6,-2.5,0.02),rotz_deg=-90)
DK.muat('08_tiang_lampu_kota.py','tiang_lampu_kiri',loc=(-5.6,-2.5,0.02),rotz_deg=-90)
# skyline jauh (gedung tinggi samar di belakang ruko, tanpa sungai)
random.seed(3)
for i,(x,h,w) in enumerate([(-13,8.5,3.2),(-9.5,6.5,2.6),(-6,9.5,3.0),(-2.5,7.0,2.4),
                            (1.5,10.0,3.4),(5.5,7.5,2.6),(9,9.0,3.0),(12.5,6.8,2.8)]):
    kotak(f'skyline{i}',(x,17.5,h/2),(w,2.5,h),
          bahan((0.55,0.65,0.78) if i%2 else (0.62,0.70,0.82),0.85,4,0.25))
    kotak(f'skyline_atap{i}',(x,17.5,h+0.12),(w*0.7,1.8,0.25),beton2)
for i,x in enumerate([-5.3,5.3]):  # pohon peneduh trotoar
    silinder(f'batang_pohon{i}',(x,2.9,0.8),0.14,1.6,coklat)
    bola(f'daun_pohon{i}',(0.82,0.82,0.9),daun if i else daun2,None,(x,2.9,2.0))
    lathe(f'pot{i}',[(0,0.34,0.34),(0.42,0.42,0.42)],bahan((0.72,0.36,0.22),0.9,10,0.4),
          None,(x,2.9,0.03))
for i,(x,y) in enumerate([(-4.3,-2.55),(4.45,-2.55),(-2.9,1.9)]):  # pot tanaman kecil
    lathe(f'pot_kecil{i}',[(0,0.20,0.20),(0.30,0.26,0.26)],
          bahan((0.72,0.36,0.22),0.9,10,0.4),None,(x,y,0.05))
    bola(f'semak_pot{i}',(0.34,0.34,0.30),daun2,None,(x,y,0.55))

# lampu gantung warung menyala (Emissive Bloom) — point light sendiri
lampu=bpy.data.lights.new('lampu_warung','POINT')
lampu.energy=18; lampu.color=(1,0.72,0.38); lampu.shadow_soft_size=0.05
lampu_ob=bpy.data.objects.new('lampu_warung',lampu)
bpy.context.scene.collection.objects.link(lampu_ob)
lampu_ob.location=(0.23,0.27,2.35)
bola('bohlam_warung',(0.055,0.055,0.07),bahan((1,0.82,0.45),0.3,40,0.03,emisi=3.0),
     None,(0.23,0.27,2.42))
# uap panci/wajan (bergerak naik di animasi.py)
uap=[]
for i in range(5):
    uap.append(bola(f'uap{i}',(0.05+i*0.012,)*3,uap_m,None,
                    (0.44+0.05*((i%3)-1),0.55,2.12+i*0.22)))

# ===== TELUR AKTOR: tray telur di meja depan + telur hero di counter =====
kotak('meja_telur',(1.95,-1.35,0.62),(0.95,0.7,0.06),kayu_ukir)
for dx in (-0.4,0.4):
    for dy in (-0.27,0.27):
        silinder(f'kaki_meja_telur{dx}{dy}',(1.95+dx,-1.35+dy,0.31),0.03,0.62,baja)
kotak('tray_telur',(1.95,-1.35,0.69),(0.82,0.56,0.07),bahan((0.62,0.48,0.32),0.95,70,0.3))
telur_tray=[]
for ix in range(5):
    for iy in range(3):
        telur_tray.append(bola(f'telur_tray{ix}_{iy}',(0.055,0.055,0.072),
            telur_m if (ix+iy)%2 else telur2,None,
            (1.66+ix*0.145,-1.51+iy*0.16,0.78)))
# telur hero di tepi counter (close-up saat disebut) + 2 pendamping
telur_hero=bola('telur_hero',(0.062,0.062,0.082),telur_m,None,(0.05,-0.02,1.55))
bola('telur_samping1',(0.058,0.058,0.076),telur2,None,(-0.10,-0.04,1.54))
bola('telur_samping2',(0.058,0.058,0.076),telur_m,None,(0.20,-0.05,1.54))
kotak('piring_telur',(0.05,-0.03,1.465),(0.42,0.30,0.025),putih)
# telur ceplok di piring meja kanan (close-up matang)
# keranjang belanja Udin + kantong plastik
lathe('keranjang',[(0,0.20,0.20),(0.30,0.26,0.26)],bahan((0.85,0.30,0.25),0.7,60,0.2),
      None,(-2.75,-2.35,0.05))
bola('kantong',(0.15,0.12,0.17),bahan((0.92,0.94,0.96),0.6,70,0.2),None,(-2.75,-2.35,0.34))

# ===== MOBIL lewat searah jalan +X, roda berputar (spoke terbaca) =====
mobil=[]; roda_mobil=[]
mobil_root=sendi('mobil_root',None,(0,0,0))
def mkotak(nama,loc,scale,mat,rot=(0,0,0)):
    ob=kotak(nama,loc,scale,mat,rot,parent=mobil_root); mobil.append(ob); return ob
mkotak('mobil_bodi',(0,0,0.62),(2.5,1.15,0.55),bahan((0.15,0.45,0.85),0.3,45,0.05))
mkotak('mobil_kabin',(-0.12,0,1.08),(1.35,1.05,0.5),bahan((0.55,0.80,0.98),0.15,35,0.04))
mkotak('mobil_atap',(-0.12,0,1.37),(1.45,1.12,0.09),bahan((0.15,0.45,0.85),0.3,45,0.05))
mkotak('mobil_lampu',(1.27,-0.34,0.68),(0.06,0.3,0.18),bahan((1.0,0.95,0.7),0.3,40,0.05,emisi=1.6))
mkotak('mobil_lampu2',(1.27,0.34,0.68),(0.06,0.3,0.18),bahan((1.0,0.95,0.7),0.3,40,0.05,emisi=1.6))
for wx in (-0.85,0.85):
    for sy in (-0.58,0.58):
        poros=sendi(f'poros{wx}_{sy}',mobil_root,(wx,sy,0.34)); roda_mobil.append(poros)
        ban=lathe(f'ban{wx}_{sy}',[(-0.11,0.34,0.34),(0.11,0.34,0.34)],
                  bahan((0.07,0.07,0.07),0.9),poros,(0,0,0))
        ban.rotation_euler=(rad(90),0,0)
        for a in (0,60,120):
            kotak(f'spoke{wx}_{sy}_{a}',(0,0,0),(0.60,0.05,0.09),baja,(0,rad(a),0),parent=poros)
        hub=lathe(f'hub{wx}_{sy}',[(-0.13,0.11,0.11),(0.13,0.11,0.11)],baja,poros,(0,0,0))
        hub.rotation_euler=(rad(90),0,0)

# ===== AYAM hidup: badan, kepala sendi (patuk/berkokok), ekor, kaki =====
ayam_root=sendi('ayam_root',None,(2.85,-1.95,0.06))
ayam_bulu=bahan((0.92,0.88,0.80),0.9,70,0.25)
ayam_coklat=bahan((0.65,0.38,0.18),0.9,70,0.25)
bola('ayam_badan',(0.20,0.26,0.19),ayam_bulu,ayam_root,(0,0,0.34),(rad(-12),0,0))
bola('ayam_sayap_kiri',(0.05,0.18,0.13),ayam_coklat,ayam_root,(-0.19,0.02,0.36),(0,0,rad(10)))
bola('ayam_sayap_kanan',(0.05,0.18,0.13),ayam_coklat,ayam_root,(0.19,0.02,0.36),(0,0,rad(-10)))
for i,a in enumerate((-28,-10,10,28)):  # ekor tegak belakang (+Y)
    bola(f'ayam_ekor{i}',(0.045,0.20,0.07),ayam_coklat,ayam_root,
         (0.07*math.sin(rad(a*2)),0.30,0.52),(rad(-48),0,rad(a)))
ayam_kepala=sendi('ayam_kepala',ayam_root,(0,-0.24,0.48))
bola('ayam_kepala_m',(0.105,0.11,0.11),ayam_bulu,ayam_kepala,(0,-0.03,0.08))
bola('ayam_paruh',(0.045,0.11,0.04),kuning,ayam_kepala,(0,-0.17,0.06))
for i in range(3):  # jengger merah
    bola(f'ayam_jengger{i}',(0.035,0.05,0.065),merah,ayam_kepala,(0,-0.08+i*0.055,0.20))
bola('ayam_pial',(0.04,0.045,0.07),merah,ayam_kepala,(0,-0.10,-0.04))
for s in (-1,1):
    bola(f'ayam_mata{s}',(0.022,0.022,0.022),bahan((0.05,0.05,0.05),0.3,40,0.03,ao=False),
         ayam_kepala,(s*0.095,-0.09,0.11))
ayam_kaki={}
for s in (-1,1):
    ksendi=sendi(f'ayam_kaki{s}',ayam_root,(s*0.09,0,0.20)); ayam_kaki[s]=ksendi
    silinder(f'ayam_kaki_m{s}',(0,0,-0.10),0.016,0.20,kuning,parent=ksendi)
    for a in (-35,0,35):
        kotak(f'ayam_jari{s}_{a}',(0.05*math.sin(rad(a)),-0.05*math.cos(rad(a))-0.02,-0.195),
              (0.025,0.11,0.02),kuning,(0,0,rad(a)),parent=ksendi)

# ===== TOKOH: Udin + Bu Sri (hijab khimar + rok) =====
udin=buat_karakter(dict(nama='udin',kulit=(0.95,0.83,0.69),rambut='belah',
    pakaian='kaos',warna_kaos=(0.47,0.47,0.47),celana=(0.20,0.20,0.32),
    ekspresi='senyum',tinggi=0.96,gemuk=0.92))  # preset Remaja Tokoh 3D
busri=buat_karakter(dict(nama='busri',kulit=(0.95,0.76,0.61),rambut='botak',
    pakaian='kaos',warna_kaos=(0.18,0.62,0.36),celana=(0.54,0.35,0.20),
    ekspresi='senyum',tinggi=0.94,gemuk=1.08))  # preset Ibu pasar Tokoh 3D
def pasang_hijab_khimar(k):
    """Khimar Tokoh 3D Claude v6 diporting persis (khimar() di
    rakit-tokoh-claude-v6.html): tudung bukaan wajah elips + penutup
    celah + lis tepi wajah + mantel KHIMAR menutup leher/kerah/
    pundak/dada. Koordinat three (x,y atas,z depan) -> Blender
    (x,-z,y) x R, asal pusat kepala. Mulut lubang bersih di bukaan."""
    R=k.R
    def jaring(nama,baris,titik):
        N=72; vs=[]; fs=[]
        for j in range(baris+1):
            for i in range(N):
                x,y,z=titik(j,i/N*2*math.pi)
                vs.append((x*R,-z*R,y*R))
        for j in range(baris):
            for i in range(N):
                a=j*N+i; b=a+N; d=j*N+(i+1)%N; e=d+N
                fs.append((a,d,b)); fs.append((d,e,b))
        me=bpy.data.meshes.new(nama); me.from_pydata(vs,[],fs); me.update()
        ob=jadi_objek(nama,me,hijab_m,k.kepala,(0,0,k.pusat),(0,0,0))
        s=ob.modifiers.new('tebal','SOLIDIFY'); s.thickness=R*0.025; s.offset=0.0
        return ob
    def tepi(f):
        x=0.73*math.cos(f); y=-0.14+0.6*math.sin(f)
        return (x,y,math.sqrt(max(0.0,1-x*x-y*y)))
    RR=(1.15,1.12,1.12)
    def tudung(j,f):
        x,y,z=tepi(f); a=math.atan2(y,x); t0=math.acos(min(1.0,z))
        t=t0+(math.pi-t0)*j/32
        return (RR[0]*math.sin(t)*math.cos(a),RR[1]*math.sin(t)*math.sin(a),
                RR[2]*math.cos(t))
    jaring('busri_hijab',32,tudung)
    jaring('busri_hijab_celah',1,
           lambda j,f: tuple(v*r for v,r in zip(tepi(f),RR if j==0 else (0.99,0.94,0.94))))
    KHIMAR=[(-0.78,0.62,0.55),(-0.95,0.78,0.68),(-1.12,0.90,0.74),
            (-1.35,0.99,0.77),(-1.60,1.05,0.76),(-1.78,1.08,0.74)]
    jaring('busri_khimar',len(KHIMAR)-1,
           lambda j,f: (KHIMAR[j][1]*math.cos(f),KHIMAR[j][0],KHIMAR[j][2]*math.sin(f)))
    lis=[(tepi(i/48*2*math.pi)[0]*RR[0]*R,-tepi(i/48*2*math.pi)[2]*RR[2]*R,
          tepi(i/48*2*math.pi)[1]*RR[1]*R) for i in range(49)]
    garis('busri_hijab_lis',lis,R*0.04,hijab_m,k.kepala,(0,0,k.pusat))
    # rok motif sampai betis (wanita rok, bukan celana)
    lathe('busri_rok',[(-0.34,0.34,0.30),(-0.12,0.30,0.26),(0.06,0.27,0.23)],
          rok_m,k.pinggul,tutup=False,tebal=0.012)
    for i in range(8):  # motif titik rok
        a=rad(i*45+12)
        bola(f'busri_rok_motif{i}',(0.035,0.035,0.035),kuning,k.pinggul,
             (0.315*math.cos(a),0.275*math.sin(a),-0.20))
pasang_hijab_khimar(busri)
chars={'udin':udin,'busri':busri}
pendukung=[  # semua preset Tokoh 3D: Kurir, Si usil, Anak skate, Anak SD
 (buat_karakter(dict(nama='pembeli_antre',kulit=(0.95,0.76,0.61),rambut='pendek',
    pakaian='kaos',warna_kaos=(0.20,0.27,0.42),celana=(0.35,0.28,0.20),
    ekspresi='senyum',tinggi=0.98)),(-2.75,-0.20,55)),
 (buat_karakter(dict(nama='pembeli_meja',kulit=(0.95,0.83,0.69),rambut='jabrik',
    pakaian='kaos',warna_kaos=(0.91,0.40,0.29),celana=(0.25,0.35,0.65),
    ekspresi='tertawa',tinggi=0.90,gemuk=0.9)),(3.35,0.55,-55)),
 (buat_karakter(dict(nama='pejalan',kulit=(0.87,0.64,0.47),rambut='jabrik',
    warna_rambut=(0.85,0.30,0.30),pakaian='kaos',warna_kaos=(0.96,0.77,0.13),
    celana=(0.22,0.22,0.25),ekspresi='senyum')),(-3.9,-2.15,90)),
 (buat_karakter(dict(nama='anak_ayam',kulit=(0.95,0.83,0.69),rambut='pendek',
    pakaian='kaos',warna_kaos=(0.97,0.97,0.97),celana=(0.72,0.19,0.23),
    ekspresi='tertawa',tinggi=0.68,gemuk=0.82)),(3.55,-1.30,-35)),
]

# ===== POSE-TO-POSE tegas =====
def pose_custom(k,nama):
    p=pose_berdiri(k); L=k.a_atas+k.a_bawah
    if nama=='tunjuk': return pose_menunjuk(k,s=1,samping=0.3)
    if nama=='tunjuk_bawah':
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
    elif nama=='tegas':  # Bu Sri galak: tunjuk lawan + tangan pinggang
        S=k.bahu[1].location; d=Vector((0.25,-0.92,0.28)).normalized()
        p['lengan'][1]=(S+d*L*0.97,(1,0.5,-0.3),'tunjuk')
        p['lengan'][-1]=((-(k.w+0.14),-0.05,k.torso_h*0.30),(-1.4,0.7,0),'buka')
        p['kepala']=(6,0,-16); p['pinggang']=(9,0,-7)
    elif nama=='hitung':
        p['lengan'][1]=((0.14,-0.44,k.torso_h*0.88),(1,0.5,-0.2),'tunjuk')
        p['lengan'][-1]=((-0.14,-0.42,k.torso_h*0.72),(-1,0.5,-0.2),'buka')
        p['kepala']=(10,-8,-14); p['pinggang']=(6,0,5)
    elif nama=='tolak':
        for s in (-1,1):
            S=k.bahu[s].location; d=Vector((s*0.35,-0.9,0.25)).normalized()
            p['lengan'][s]=(S+d*L*0.92,(s,0.6,-0.3),'buka')
        p['kepala']=(2,0,12); p['pinggang']=(-6,0,0)
    elif nama=='serah':  # menyerahkan piring/telur ke depan
        for s in (-1,1):
            p['lengan'][s]=((s*0.20,-0.58,k.torso_h*0.62),(s,0.6,-0.1),'buka')
        p['kepala']=(6,0,-8); p['pinggang']=(10,0,0)
    elif nama=='terima':
        for s in (-1,1):
            p['lengan'][s]=((s*0.22,-0.52,k.torso_h*0.55),(s,0.6,0),'buka')
        p['kepala']=(12,0,8); p['pinggang']=(12,0,0)
    elif nama=='pegang_telur':  # satu tangan angkat telur setinggi dada
        p['lengan'][1]=((0.26,-0.46,k.torso_h*0.95),(1,0.5,-0.4),'kepal')
        p['lengan'][-1]=((-k.w-0.10,-0.25,k.torso_h*0.4),(-1,0.5,0),'buka')
        p['kepala']=(4,0,-20); p['pinggang']=(5,0,-4)
    elif nama=='aduk':  # tangan ke wajan/panci
        p['pinggang']=(16,0,-8); p['kepala']=(14,0,10)
        p['lengan'][1]=((0.30,-0.55,k.torso_h*0.60),(1,0.7,0.2),'kepal')
        p['lengan'][-1]=((-k.w-0.08,-0.30,k.torso_h*0.45),(-1,0.6,0),'buka')
    elif nama=='makan':  # sendok ke mulut
        p['lengan'][1]=((0.12,-0.38,k.torso_h+0.30),(1,0.5,-0.3),'kepal')
        p['lengan'][-1]=((-0.20,-0.46,k.torso_h*0.55),(-1,0.5,0),'buka')
        p['kepala']=(6,0,-10); p['pinggang']=(6,0,0)
    elif nama=='lambai':
        S=k.bahu[1].location; d=Vector((0.55,-0.15,1.0)).normalized()
        p['lengan'][1]=(S+d*L*0.95,(1,0.2,-0.6),'buka'); p['kepala']=(0,-9,0)
    elif nama=='jalan': return pose_jalan(k,1.1)
    elif nama=='jatuh':  # batin jatuh: terduduk kaget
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

# ===== COATING (clearcoat): lapisan kinclong selektif =====
# Hanya permukaan yang memang berlapis di dunia nyata: cat gerobak,
# panci/seng/besi cat, kaca etalase, plastik, botol, saus, bodi mobil,
# cangkang telur, piring, keranjang. Kain/hijab/kulit/kayu/tanah/
# paving TIDAK dicoating — Roughness Map kusamnya dipertahankan.
_COAT_MAT={'CatGerobak':(0.85,0.15),'PanciKinclong':(0.7,0.10),
 'Seng':(0.65,0.14),'BesiCat':(0.8,0.16),'PlastikMerah':(0.9,0.10),
 'BotolHijau':(0.95,0.06),'Saus':(0.9,0.08),'Kaca':(1.0,0.03)}
_COAT_OBJEK=[('mobil_bodi',(1.0,0.08)),('mobil_atap',(1.0,0.08)),
 ('mobil_kabin',(1.0,0.04)),('telur_',(0.55,0.22)),
 ('piring_telur',(0.9,0.08)),('keranjang',(0.8,0.14)),
 ('kantong',(0.7,0.18)),('bohlam_warung',(1.0,0.03)),
 ('hub',(0.7,0.12)),('spoke',(0.7,0.12)),('kaki_meja_telur',(0.7,0.12))]
def _pasang_coating():
    n=0
    for ob in list(bpy.data.objects):
        if ob.type!='MESH': continue
        resep=None
        for awalan,r in _COAT_OBJEK:
            if ob.name.startswith(awalan): resep=r; break
        for slot in ob.material_slots:
            m=slot.material
            if m is None or not m.use_nodes: continue
            r=resep or _COAT_MAT.get(m.name.split('.')[0])
            if not r: continue
            m=m.copy(); m.name=m.name+'_coat'; slot.material=m
            bsdf=next((x for x in m.node_tree.nodes
                       if x.type=='BSDF_PRINCIPLED'),None)
            if bsdf is None: continue
            w='Coat Weight' if 'Coat Weight' in bsdf.inputs else 'Clearcoat'
            cr='Coat Roughness' if 'Coat Roughness' in bsdf.inputs \
               else 'Clearcoat Roughness'
            bsdf.inputs[w].default_value=r[0]
            bsdf.inputs[cr].default_value=r[1]
            if 'Coat IOR' in bsdf.inputs:
                bsdf.inputs['Coat IOR'].default_value=1.45
            # coating mengikuti bump permukaan (kulit jeruk cat)
            if 'Coat Normal' in bsdf.inputs and bsdf.inputs['Normal'].links:
                m.node_tree.links.new(
                    bsdf.inputs['Normal'].links[0].from_socket,
                    bsdf.inputs['Coat Normal'])
            n+=1
    print(f'COATING clearcoat terpasang di {n} slot material')
_pasang_coating()

# ===== LIGHTING 3 titik + praktis (5 istilah tetap) =====
dunia=bpy.data.worlds.new('dunia'); sc.world=dunia; dunia.use_nodes=True
bg=next(n for n in dunia.node_tree.nodes if n.type=='BACKGROUND')
bg.inputs['Color'].default_value=(0.50,0.72,0.96,1); bg.inputs['Strength'].default_value=0.75
# 1) KEY: matahari Directional Shadow (sudut kecil 0,8 deg, bayangan tegas)
matahari=bpy.data.lights.new('matahari','SUN'); matahari.energy=3.2; matahari.angle=rad(0.8)
matahari.color=(1.0,0.96,0.88)
pasang(bpy.data.objects.new('matahari',matahari),rot=(rad(42),rad(-32),0))
def _arah_cahaya(ob,dari,ke):
    ob.location=dari
    ob.rotation_euler=(Vector(ke)-Vector(dari)).to_track_quat('-Z','Y').to_euler()
    return ob
# 2) FILL: area besar dingin dari depan-kiri, lembut tanpa bayangan,
#    wajah/dialog terbaca, bayangan matahari tidak pekat
_fill=bpy.data.lights.new('fill_depan','AREA'); _fill.energy=200
_fill.shape='DISK'; _fill.size=6.0; _fill.color=(0.85,0.92,1.0)
try: _fill.cycles.cast_shadow=False
except Exception: pass
_arah_cahaya(pasang(bpy.data.objects.new('fill_depan',_fill)),
             (-5.5,-7.0,4.5),(0.2,0.0,1.2))
# 3) RIM: dari belakang-atas kanan, tanpa bayangan, tepi hijab/kepala
#    dan atap gerobak terpisah dari latar ruko/skyline
_rim=bpy.data.lights.new('rim_belakang','SUN'); _rim.energy=1.1
_rim.angle=rad(2.5); _rim.color=(0.90,0.95,1.0)
try: _rim.cycles.cast_shadow=False
except Exception: pass
_arah_cahaya(pasang(bpy.data.objects.new('rim_belakang',_rim)),
             (6.0,8.0,7.0),(0.0,0.0,1.0))
# 4) PRAKTIS: lampu gantung warung lebih hangat/terang (bloom tetap)
lampu.energy=26
cam=bpy.data.cameras.new('kamera'); cam.sensor_fit='HORIZONTAL'
camob=pasang(bpy.data.objects.new('kamera',cam)); sc.camera=camob
sc.render.engine='CYCLES'; sc.cycles.samples=int(os.environ.get('SAMPLES','16'))
sc.cycles.use_denoising=True
sc.cycles.max_bounces=5; sc.cycles.diffuse_bounces=2; sc.cycles.glossy_bounces=3
sc.cycles.transmission_bounces=2; sc.cycles.transparent_max_bounces=4
sc.cycles.sample_clamp_indirect=3.0
sc.cycles.use_adaptive_sampling=True; sc.cycles.adaptive_threshold=0.05
for _m in bpy.data.materials:
    if _m.use_nodes:
        for _n in _m.node_tree.nodes:
            if _n.type=='AMBIENT_OCCLUSION': _n.samples=2
sc.render.resolution_x,sc.render.resolution_y=720,1280; sc.render.resolution_percentage=100
sc.view_settings.view_transform='Standard'
bloom(sc)

def P(x,y,yaw): return (x,y,yaw)
# Posisi baku: Udin depan-kiri gerobak, Bu Sri belakang gerobak kanan.
# Dialog berhadapan diagonal; yaw dibatasi agar wajah 3/4 terbaca.
U=P(-1.05,-1.25,52); B=P(2.15,-0.45,-55)
SHOTS=[
 dict(baris=(1, 1),framing='wide pembuka kota: Udin tunjuk telur, warung+skyline+mobil',lens=30,
   pos={'udin':P(-2.2,-1.8,78),'busri':B},eks={'udin':'senyum','busri':'senyum'},
   pose={'udin':'tunjuk_bawah','busri':'pinggang'},cam=(0.2,-7.4,2.7),tgt=(0.2,0.7,1.35),ayam='patuk'),
 dict(baris=(2, 2),framing='medium Bu Sri jawab balik gerobak, semua telur dari ayam',lens=42,
   pos={'udin':P(-1.9,-1.7,68),'busri':B},eks={'udin':'senyum','busri':'senyum'},
   pose={'udin':'tunjuk','busri':'tegas'},cam=(-3.4,-5.6,2.0),tgt=(-0.8,-0.2,1.1),ayam='waspada'),
 dict(baris=(3, 3),framing='Udin tunjuk ayam: bonus ayam ikut pulang?',lens=44,
   pos={'udin':U,'busri':B},eks={'udin':'senyum','busri':'senyum'},
   pose={'udin':'tolak','busri':'tolak'},cam=(-0.4,-5.8,2.0),tgt=(0.0,0.2,1.15),ayam='patuk'),
 dict(baris=(4, 4),framing='Bu Sri menolak: ayam tidak ikut, cuma telur',lens=48,
   pos={'udin':P(-1.25,-1.15,58),'busri':P(2.05,-0.50,-58)},eks={'udin':'senyum','busri':'senyum'},
   pose={'udin':'mikir','busri':'pinggang'},cam=(-2.8,-4.6,1.9),tgt=(-0.4,0.2,1.1),ayam='patuk'),
 dict(baris=(5, 5),framing='Udin mikir: ayam sudah dikasih nama',lens=50,
   pos={'udin':U,'busri':P(2.05,-0.50,-58)},eks={'udin':'kaget','busri':'marah'},
   pose={'udin':'lambai','busri':'hitung'},cam=(-0.5,-5.4,2.0),tgt=(1.1,-0.4,1.2),ayam='waspada'),
 dict(baris=(6, 7),framing='Bu Sri tanya nama, Udin lambai: Alpukat!',lens=55,
   pos={'udin':P(-1.35,-1.2,55),'busri':P(2.05,-0.50,-58)},eks={'udin':'kaget','busri':'senyum'},
   pose={'udin':'tunjuk_bawah','busri':'pegang_telur'},cam=(0.05,-2.35,1.85),tgt=(0.08,0.15,1.47),ayam='patuk'),
 dict(baris=(8, 8),framing='Bu Sri hitung jari: cerita tiga kali',lens=52,
   pos={'udin':P(-0.95,-1.3,38),'busri':B},eks={'udin':'kaget','busri':'senyum'},
   pose={'udin':'tunjuk','busri':'tegas'},cam=(-1.5,-4.7,1.85),tgt=(-0.7,-0.5,1.2),ayam='waspada'),
 dict(baris=(9, 10),framing='TRIGGER telur: CLOSE-UP telur hero, jaga jangan retak',lens=48,
   pos={'udin':U,'busri':P(2.05,-0.50,-58)},eks={'udin':'senyum','busri':'senyum'},
   pose={'udin':'mikir','busri':'hitung'},cam=(2.3,-4.2,2.0),tgt=(0.3,0.3,1.2),ayam='patuk'),
 dict(baris=(11, 12),framing='Udin tunjuk kamera OTW, Bu Sri bingung',lens=46,
   pos={'udin':P(-1.55,-0.55,72),'busri':P(1.95,-0.35,-68)},eks={'udin':'senyum','busri':'senyum'},
   pose={'udin':'tunjuk','busri':'pinggang'},cam=(0.2,-6.0,2.1),tgt=(0.2,0.2,1.15),ayam='patuk'),
 dict(baris=(13, 14),framing='OTW batin vs telur tetap dibayar, dialog berhadapan',lens=44,
   pos={'udin':P(-0.7,-1.35,30),'busri':B},eks={'udin':'kaget','busri':'kaget'},
   pose={'udin':'angkat2','busri':'kepala'},cam=(3.6,-5.2,1.7),tgt=(1.6,-0.7,0.85),ayam='berkokok'),
 dict(baris=(15, 16),framing='bayar batin vs kasir butuh fisik, Bu Sri hitung',lens=46,
   pos={'udin':P(0.9,-1.75,62),'busri':B},eks={'udin':'tertawa','busri':'senyum'},
   pose={'udin':'tunjuk','busri':'pinggang'},cam=(0.4,-6.2,2.0),tgt=(1.2,-0.6,0.95),ayam='berkokok'),
 dict(baris=(17, 18),framing='dialog samping gerobak: telur bagus kulit mulus',lens=48,
   pos={'udin':U,'busri':P(2.05,-0.50,-58)},eks={'udin':'senyum','busri':'senyum'},
   pose={'udin':'kepala','busri':'tegas'},cam=(-1.9,-5.5,2.1),tgt=(0.6,-0.6,1.1),ayam='patuk'),
 dict(baris=(19, 20),framing='AYAM BERKOKOK: mata rontgen? bukan dukun',lens=55,
   pos={'udin':P(-0.6,-1.3,45),'busri':P(1.85,-0.25,-55)},eks={'udin':'kaget','busri':'senyum'},
   pose={'udin':'angkat2','busri':'serah'},cam=(1.95,-2.5,1.65),tgt=(1.95,-0.35,1.0),ayam='waspada'),
 dict(baris=(21, 22),framing='Udin pegang kepala: dompet ketinggalan',lens=38,
   pos={'udin':U,'busri':B},eks={'udin':'senyum','busri':'senyum'},
   pose={'udin':'mikir','busri':'tegas'},cam=(-0.2,-7.4,2.8),tgt=(0.1,0.4,1.15),ayam='patuk'),
 dict(baris=(23, 24),framing='ngutang dulu vs telur diambil setelah bayar',lens=50,
   pos={'udin':P(-0.85,-1.3,35),'busri':P(2.05,-0.50,-58)},eks={'udin':'senyum','busri':'senyum'},
   pose={'udin':'tepuk','busri':'tegas'},cam=(-2.2,-4.8,1.9),tgt=(-0.5,-0.3,1.15),ayam='patuk'),
 dict(baris=(25, 26),framing='itu nabung: CLOSE-UP tray telur aman di warung',lens=48,
   pos={'udin':P(-0.35,-1.15,48),'busri':P(2.05,-0.50,-58)},eks={'udin':'senyum','busri':'senyum'},
   pose={'udin':'kepala','busri':'lambai'},cam=(-2.6,-4.4,2.0),tgt=(0.1,0.2,1.15),ayam='waspada'),
 dict(baris=(27, 28),framing='Alpukat setuju, pembeli lain reaksi ramai',lens=50,
   pos={'udin':P(-0.55,-1.45,30),'busri':B},eks={'udin':'kaget','busri':'kaget'},
   pose={'udin':'jatuh','busri':'angkat2'},cam=(-1.7,-4.9,1.85),tgt=(-0.4,-0.5,1.2),ayam='patuk'),
 dict(baris=(29, 30),framing='hiburan gratis, telur tetap bayar',lens=52,
   pos={'udin':P(-0.75,-1.4,25),'busri':P(2.05,-0.50,-58)},eks={'udin':'kaget','busri':'senyum'},
   pose={'udin':'angkat2','busri':'pinggang'},cam=(-0.9,-5.0,1.9),tgt=(-0.3,-0.4,1.2),ayam='berkokok'),
 dict(baris=(31, 31),framing='Udin lapar batin, pegang kepala',lens=50,
   pos={'udin':U,'busri':P(2.05,-0.35,-48)},eks={'udin':'tertawa','busri':'tertawa'},
   pose={'udin':'tepuk','busri':'tertawa'},cam=(-2.1,-5.3,2.0),tgt=(0.8,-0.5,1.1),ayam='patuk'),
 dict(baris=(32, 32),framing='Bu Sri lambai: makan pakai batin',lens=48,
   pos={'udin':P(-0.45,-1.5,12),'busri':P(2.05,-0.50,-58)},eks={'udin':'tertawa','busri':'senyum'},
   pose={'udin':'tunjuk','busri':'lambai'},cam=(-0.4,-5.4,1.95),tgt=(-0.1,-0.4,1.2),ayam='waspada'),
 dict(baris=(33, 33),framing='Udin JATUH batin, fisik ikut sakit',lens=34,
   pos={'udin':P(-1.15,-1.35,28),'busri':P(1.35,-0.85,-28)},eks={'udin':'tertawa','busri':'tertawa'},
   pose={'udin':'tertawa','busri':'tepuk'},cam=(0.1,-7.6,2.7),tgt=(0.2,0.3,1.1),ayam='berkokok'),
 dict(baris=(34, 34),framing='closing wide: bawa uang beneran, semua tertawa+mobil',lens=30,
   pos={'udin':P(-1.6,-1.8,45),'busri':B},eks={'udin':'senyum','busri':'senyum'},
   pose={'udin':'lambai','busri':'lambai'},cam=(-0.6,-8.6,3.4),tgt=(0.1,0.9,1.25),ayam='patuk'),
]

# Urutan shot final mengikuti dialog.txt 34 baris (definisi di atas
# diurut ulang; kamera/framing banyak, pose-to-pose).
_URUT=[1,5,11,3,4,7,8,6,20,9,12,16,10,14,15,13,21,18,17,19,2,22]
SHOTS=[SHOTS[i-1] for i in _URUT]
_BARIS=[(1,1),(2,2),(3,3),(4,4),(5,5),(6,7),(8,8),(9,10),(11,12),(13,14),
        (15,16),(17,18),(19,20),(21,22),(23,24),(25,26),(27,28),(29,30),
        (31,31),(32,32),(33,33),(34,34)]
_FRAMING=['wide pembuka kota: Udin tunjuk telur, warung+skyline+mobil',
 'close Bu Sri jawab balik gerobak: semua telur dari ayam',
 'Udin tunjuk ayam: bonus ayam ikut pulang?',
 'Bu Sri menolak: ayam tidak ikut, cuma telur',
 'Udin mikir: ayam sudah dikasih nama',
 'Bu Sri tanya nama, Udin angkat tangan: Alpukat!',
 'Bu Sri hitung jari: cerita tiga kali',
 'TRIGGER telur: CLOSE-UP telur hero, jaga jangan retak',
 'Udin tunjuk kamera OTW, Bu Sri bingung',
 'OTW batin vs telur tetap dibayar, dialog berhadapan samping',
 'bayar batin vs kasir butuh fisik, Bu Sri hitung',
 'Bu Sri serahkan telur, kulit mulus tidak retak',
 'AYAM BERKOKOK: mata rontgen? bukan dukun',
 'ramai pembeli: dompet ketinggalan, Bu Sri tegas',
 'ngutang dulu vs telur diambil setelah bayar',
 'itu nabung: CLOSE-UP tray telur aman di warung',
 'Alpukat setuju, semua tertawa ramai',
 'hiburan gratis, telur tetap bayar',
 'Udin lapar batin, pegang kepala',
 'Bu Sri samping gerobak: makan pakai batin',
 'Udin JATUH batin di trotoar, Bu Sri kaget',
 'closing wide: bawa uang beneran, lambai+mobil+skyline']
_POSE=[('tunjuk_bawah','pinggang'),('kepala','tegas'),('tunjuk','pinggang'),
 ('tolak','tolak'),('mikir','pinggang'),('angkat2','tegas'),('mikir','hitung'),
 ('tunjuk_bawah','pegang_telur'),('tunjuk','lambai'),('tunjuk','pinggang'),
 ('hitung','hitung'),('terima','serah'),('angkat2','kepala'),('kepala','tegas'),
 ('hitung','tegas'),('angkat2','serah'),('tertawa','tepuk'),('angkat2','pinggang'),
 ('kepala','silang'),('tepuk','tertawa'),('jatuh','angkat2'),('lambai','lambai')]
_EKS=[('senyum','senyum'),('senyum','senyum'),('tertawa','senyum'),('senyum','senyum'),
 ('senyum','senyum'),('kaget','marah'),('senyum','senyum'),('kaget','senyum'),
 ('tertawa','senyum'),('senyum','senyum'),('senyum','senyum'),('senyum','senyum'),
 ('kaget','kaget'),('kaget','marah'),('senyum','senyum'),('kaget','senyum'),
 ('tertawa','tertawa'),('kaget','senyum'),('senyum','senyum'),('tertawa','tertawa'),
 ('kaget','kaget'),('senyum','senyum')]
_AYAM=['patuk','waspada','berkokok','waspada','patuk','patuk','waspada','patuk',
 'waspada','patuk','patuk','waspada','berkokok','patuk','waspada','patuk',
 'berkokok','berkokok','patuk','patuk','waspada','patuk']
for _i,_sh in enumerate(SHOTS):
    _sh['baris']=_BARIS[_i]; _sh['framing']=_FRAMING[_i]; _sh['ayam']=_AYAM[_i]
    _sh['pose']={'udin':_POSE[_i][0],'busri':_POSE[_i][1]}
    _sh['eks']={'udin':_EKS[_i][0],'busri':_EKS[_i][1]}

def pose_ayam(mode,idx):
    """Ayam hidup: patuk tanah / waspada / berkokok kepala tegak."""
    if mode=='berkokok':
        ayam_kepala.rotation_euler=(rad(-52),0,0); ayam_root.rotation_euler=(0,0,rad(-18))
    elif mode=='waspada':
        ayam_kepala.rotation_euler=(rad(-8),0,rad(24)); ayam_root.rotation_euler=(0,0,rad(14))
    else:
        ayam_kepala.rotation_euler=(rad(46),0,0); ayam_root.rotation_euler=(0,0,rad(-30+idx*4))
    ayam_root.location=(2.85+0.12*math.sin(idx*1.7),-1.95+0.08*math.cos(idx*1.3),0.06)
    for s in (-1,1):
        ayam_kaki[s].rotation_euler=(rad(14 if (idx+s)%2 else -14),0,0)

outdir=os.path.join(BASE,'stills'); os.makedirs(outdir,exist_ok=True)
only=[int(x) for x in os.environ.get('SHOTS','').split(',') if x]
for idx,sh in enumerate(SHOTS,1):
    if only and idx not in only: continue
    for nm,k in chars.items():
        x,y,yaw=sh['pos'][nm]
        if idx==16 and nm=='busri': x,y=2.65,0.35
        if idx==21 and nm=='udin': x,y=-0.85,-1.95
        lawan='busri' if nm=='udin' else 'udin'
        tgt=(0.05,-0.02) if idx in (8,16) else (2.85,-1.95) if idx in (3,13) else (0.0,-6.0) if idx in (9,22) else sh['pos'][lawan][:2]
        mau=math.degrees(math.atan2(tgt[0]-x,-(tgt[1]-y)))
        total=max(-65.0,min(65.0,mau)); yaw=max(-35.0,min(35.0,total))
        toleh=max(-30.0,min(30.0,total-yaw))
        k.root.location=(x,y,0.06); k.root.rotation_euler=(0,0,rad(yaw))
        set_ekspresi(k,sh['eks'][nm])
        _p=pose_custom(k,sh['pose'][nm])
        _ax,_ay,_az=_p['kepala']; _p['kepala']=(_ax,_ay,max(-55.0,min(55.0,toleh+_az*0.3)))
        terapkan_pose(k,_p)
    siklus=['lambai','tunjuk','jalan','tepuk','mikir','pinggang','angkat2','silang']
    for j,(k,(x,y,yaw)) in enumerate(pendukung):
        px=x+(0.55*((idx+j)%5)-1.1) if k.cfg['nama']=='pejalan' else x
        k.root.location=(px,y,0.06); k.root.rotation_euler=(0,0,rad(yaw))
        terapkan_pose(k,pose_custom(k,siklus[(idx+j*2)%len(siklus)]))
    pose_ayam(sh['ayam'],idx)
    mobil_x=[-3.4,5.4,-5.2,4.9,5.5,-4.8,5.3,-5.0,4.8,-5.4,5.1,-4.6,5.5,-5.1,5.0,-5.3,3.6,-4.7,5.4,-5.5,4.8,-3.6][idx-1]
    mobil_root.location=(mobil_x,-4.7,0.03)
    for poros in roda_mobil: poros.rotation_euler=(0,-mobil_x/0.34,0)
    cam.lens=sh['lens']
    camob.location=sh['cam']
    camob.rotation_euler=(Vector(sh['tgt'])-Vector(sh['cam'])).to_track_quat('-Z','Y').to_euler()
    bpy.context.view_layer.update()
    if audit:
        try:
            temuan=audit.audit_shot(karakter=['udin_root','busri_root']+
                [k.cfg['nama']+'_root' for k,_ in pendukung],
                kamera=camob,duduk=('udin_root',) if idx==21 else (),label=f'shot{idx:02d}')
            print(f'AUDIT shot{idx:02d} [{sh["framing"]}]:',temuan if temuan else 'BERSIH')
        except Exception as e: print(f'AUDIT shot{idx:02d} GAGAL',e)
    sc.render.filepath=os.path.join(outdir,f'shot-{idx:02d}.png')
    bpy.ops.render.render(write_still=True)
    print('STILL',idx,sh['framing'],'selesai',flush=True)
print('SEMUA STILL SELESAI')
