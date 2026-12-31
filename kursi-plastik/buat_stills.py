# buat_stills.py — Kursi Plastik: dunia kota warung kaki lima + still 22 shot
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
    return not (p.x>0.95 and p.y<-0.35) and not (p.y<-0.95 and p.x>0.3)  # bangku merah tengah/kanan disaring: panggung kursi biru+Roni
DK.muat('07_warung_kaki_lima.py','warung',loc=(0,0.55,0.06),skala=1.45,saring=_saring_warung)
# latar ruko DIPERBANYAK (perintah bos 30 Des): deret depan 3 blok
# ruko berdampingan + deret belakang 3 blok lebih tinggi, skyline tetap
DK.muat('02_gedung_kota_ruko.py','gedung_ruko',loc=(0,7.6,-0.1),skala=0.95)
# lebar 1 blok ruko = 12 m x skala; jarak antar blok = lebarnya
# persis (berdampingan, tidak tumpang tindih/hitam)
DK.muat('02_gedung_kota_ruko.py','gedung_ruko_kiri',loc=(-11.4,7.6,-0.1),skala=0.95)
DK.muat('02_gedung_kota_ruko.py','gedung_ruko_kanan',loc=(11.4,7.6,-0.1),skala=0.95)
DK.muat('02_gedung_kota_ruko.py','gedung_ruko_belakang1',loc=(-14.4,12.5,-0.1),skala=1.2)
DK.muat('02_gedung_kota_ruko.py','gedung_ruko_belakang2',loc=(0,12.5,-0.1),skala=1.2)
DK.muat('02_gedung_kota_ruko.py','gedung_ruko_belakang3',loc=(14.4,12.5,-0.1),skala=1.2)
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
for i,(x,y) in enumerate([(-4.85,-2.62),(4.45,-2.62),(-2.9,1.9)]):  # pot tanaman kecil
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

# meja warung kanan (piring/gelas, bukan aktor)
kotak('meja_telur',(3.7,-0.9,0.62),(0.95,0.7,0.06),kayu_ukir)
for dx in (-0.4,0.4):
    for dy in (-0.27,0.27):
        silinder(f'kaki_meja_telur{dx}{dy}',(3.7+dx,-0.9+dy,0.31),0.03,0.62,baja)
kotak('piring_telur',(3.55,-0.9,0.67),(0.34,0.26,0.025),putih)
bola('gelas_meja',(0.06,0.06,0.09),bahan((0.55,0.80,0.98),0.15,35,0.04),None,(3.9,-0.8,0.74))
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
        ban=lathe(f'ban{wx}_{sy}',[(-0.11,0.24,0.24),(-0.11,0.34,0.34),
                  (0.11,0.34,0.34),(0.11,0.24,0.24),(-0.11,0.24,0.24)],
                  bahan((0.07,0.07,0.07),0.9),poros,(0,0,0),tutup=False)
        ban.rotation_euler=(rad(90),0,0)
        for a in (0,60,120):
            kotak(f'spoke{wx}_{sy}_{a}',(0,0,0),(0.60,0.05,0.09),baja,(0,rad(a),0),parent=poros)
        hub=lathe(f'hub{wx}_{sy}',[(-0.13,0.11,0.11),(0.13,0.11,0.11)],baja,poros,(0,0,0))
        hub.rotation_euler=(rad(90),0,0)


# ===== MOTOR lewat jalur berlawanan (-X), sesekali saja =====
# Semua kendaraan 10 istilah paten (bos 30 Des): Subdivision
# Surfaces, Panel Gaps, Clear Coat, Refraction, Cabin/Cockpit
# Detail, Wheel Detail, Emissive Lights, Contact Shadow,
# Suspension Travel (animasi), Motion Blur (render).
motor=[]; roda_motor=[]
motor_root=sendi('motor_root',None,(30,-3.85,-3))
def mkotak2(nama,loc,scale,mat,rot=(0,0,0)):
    ob=kotak(nama,loc,scale,mat,rot,parent=motor_root); motor.append(ob); return ob
_motor_cat=bahan((0.85,0.15,0.12),0.3,45,0.05)   # merah kinclong
_motor_hitam=bahan((0.08,0.08,0.09),0.75,50,0.1)
mkotak2('motor_dek',(-0.05,0,0.32),(0.58,0.36,0.07),_motor_hitam)  # pijakan terbuka
mkotak2('motor_perisai',(-0.50,0,0.63),(0.11,0.44,0.66),_motor_cat,(0,rad(-13),0))
mkotak2('motor_bodi_belakang',(0.40,0,0.58),(0.78,0.42,0.36),_motor_cat)
mkotak2('motor_jok',(0.32,0,0.82),(0.74,0.36,0.11),_motor_hitam)
mkotak2('motor_kaca_depan',(-0.56,0,1.02),(0.03,0.40,0.30),
        bahan((0.65,0.85,0.98),0.08,35,0.03),(0,rad(-18),0))  # Refraction
mkotak2('motor_lampu_depan',(-0.585,0,0.80),(0.05,0.26,0.16),
        bahan((1.0,0.95,0.7),0.25,40,0.04,emisi=1.8))          # Emissive
mkotak2('motor_lampu_belakang',(0.805,0,0.66),(0.05,0.22,0.11),
        bahan((0.95,0.10,0.08),0.3,40,0.04,emisi=1.4))         # Emissive
for _sy in (-0.225,0.225):  # Panel Gaps bodi samping
    mkotak2(f'motor_panel_gap{_sy}',(0.18,_sy,0.58),(0.02,0.012,0.30),
            bahan((0.05,0.05,0.06),0.7,40,0.05))
    mkotak2(f'motor_panel_gap_perisai{_sy}',(-0.50,_sy*0.98,0.63),
            (0.10,0.012,0.02),bahan((0.05,0.05,0.06),0.7,40,0.05))
# Cockpit Detail: setang+grip+spidometer+spion
_setang=silinder('motor_setang',(-0.40,0,1.00),0.022,0.58,baja,(rad(90),0,0),parent=motor_root)
motor.append(_setang)
for _sy in (-0.27,0.27):
    _grip=silinder(f'motor_grip{_sy}',(-0.40,_sy,1.00),0.032,0.11,_motor_hitam,(rad(90),0,0),parent=motor_root)
    motor.append(_grip)
    _tangkai=silinder(f'motor_tangkai_spion{_sy}',(-0.42,_sy*0.82,1.13),0.012,0.26,baja,(rad(18 if _sy>0 else -18),0,0),parent=motor_root)
    motor.append(_tangkai)
    mkotak2(f'motor_spion{_sy}',(-0.42,_sy,1.27),(0.03,0.15,0.10),
            bahan((0.75,0.88,0.98),0.05,35,0.02))  # kaca spion Refraction
mkotak2('motor_spidometer',(-0.43,0,1.03),(0.09,0.20,0.07),_motor_hitam,(0,rad(-25),0))
mkotak2('motor_layar_spido',(-0.465,0,1.05),(0.02,0.15,0.045),
        bahan((0.55,0.90,1.0),0.2,40,0.03,emisi=0.8))
# garpu depan + sok belakang + knalpot
for _sy in (-0.09,0.09):
    _garpu=silinder(f'motor_garpu{_sy}',(-0.60,_sy,0.48),0.025,0.55,baja,(0,rad(14),0),parent=motor_root)
    motor.append(_garpu)
    _sok=silinder(f'motor_sok{_sy}',(0.52,_sy*1.6,0.50),0.03,0.42,baja,(0,rad(-18),0),parent=motor_root)
    motor.append(_sok)
_knalpot=silinder('motor_knalpot',(0.55,0.24,0.30),0.055,0.55,baja,(0,rad(90),0),parent=motor_root)
motor.append(_knalpot)
for _wx in (-0.66,0.62):  # Wheel Detail: ban+spoke+cakram+hub
    _poros=sendi(f'poros_motor{_wx}',motor_root,(_wx,0,0.26)); roda_motor.append(_poros)
    _ban=lathe(f'motor_ban{_wx}',[(-0.055,0.175,0.175),(-0.055,0.26,0.26),
               (0.055,0.26,0.26),(0.055,0.175,0.175),(-0.055,0.175,0.175)],
               bahan((0.07,0.07,0.07),0.9),_poros,(0,0,0),tutup=False)
    _ban.rotation_euler=(rad(90),0,0); motor.append(_ban)
    for _a in (0,60,120):
        _sp=kotak(f'motor_spoke{_wx}_{_a}',(0,0,0),(0.44,0.035,0.06),baja,
                  (0,rad(_a),0),parent=_poros); motor.append(_sp)
    _cakram=lathe(f'motor_cakram{_wx}',[(-0.065,0.11,0.11),(0.065,0.11,0.11)],
                  baja,_poros,(0,0,0))
    _cakram.rotation_euler=(rad(90),0,0); motor.append(_cakram)
    # Contact Shadow: cakram gelap tipis di bawah ban
    bola(f'motor_bayang_kontak{_wx}',(0.34,0.16,0.012),
         bahan((0.05,0.05,0.05),1.0,20,0.0,ao=False),motor_root,(_wx,0,0.012))
for _wx in (-0.85,0.85):  # Contact Shadow mobil juga
    for _sy in (-0.58,0.58):
        bola(f'mobil_bayang_kontak{_wx}_{_sy}',(0.44,0.20,0.012),
             bahan((0.05,0.05,0.05),1.0,20,0.0,ao=False),mobil_root,(_wx,_sy,0.012))
# pengendara Tokoh 3D duduk di jok, tangan ke grip, kaki di dek
pengendara=buat_karakter(dict(nama='pengendara',kulit=(0.87,0.64,0.47),
    rambut='pendek',penutup='helm_kuning',pakaian='kaos',
    warna_kaos=(0.15,0.45,0.75),celana=(0.20,0.20,0.25),
    ekspresi='senyum',tinggi=0.95,gemuk=0.95))
pengendara.root.parent=motor_root
pengendara.root.location=(0.30,0,0.10)
pengendara.root.rotation_euler=(0,0,rad(-90))  # hadap -X searah motor
_p=pose_berdiri(pengendara)
_p['kaki']={1:(72,78,0),-1:(72,78,0)}
_p['pinggang']=(10,0,0); _p['kepala']=(-4,0,0)
_p['duduk_z']=0.98  # pinggul di atas jok (jok atas z 0,875 lokal motor)
for _s in (-1,1):
    _p['lengan'][_s]=((_s*0.27,-0.52,pengendara.torso_h*0.62),(_s,0.6,0.2),'kepal')
terapkan_pose(pengendara,_p)

# ===== KURSI PLASTIK BIRU AKTOR (dibawa/diletakkan/dilap/diduduki) =====
kursi_m=bahan((0.04,0.32,0.95),0.30,60,0.02)  # plastik mulus, bukan batu   # plastik biru kinclong (coating di bawah)
kursi_m2=bahan((0.10,0.45,0.98),0.38,60,0.08)
lap_m=bahan((0.98,0.85,0.25),0.95,90,0.3)      # kain lap kuning kusam
def buat_kursi(nama,mat):
    """Kursi plastik monobloc asli (kursi RT/warung Indonesia):
    cetakan SATU badan — sandaran bilah VERTIKAL melengkung + rel
    atas melengkung, dudukan trapesium (depan lebih lebar) bibir
    depan membulat + slot drainase, kaki belakang menyatu naik jadi
    tiang sandaran, kaki melebar (splayed) menebal, rok/apron
    cetakan di bawah dudukan, TANPA palang tangga horizontal
    (itu kursi kayu). Semua tepi dibevel = plastik cetakan.
    TANPA SAMBUNGAN TERLIHAT (perintah bos 30 Des): bagian-bagian
    di bawah hanya cetakan awal yang saling menembus dalam, lalu
    DISATUKAN jadi SATU mesh + voxel remesh + corrective smooth —
    persimpangan bilah/rel/kaki/apron/dudukan meleleh jadi fillet
    mulus satu cetakan, bukan rakitan kotak. Slot gelap tempelan
    di dudukan dibuang (terbaca sambungan)."""
    root=sendi(nama+'_root',None,(0,0,0))
    bagian=[]
    def kk(n,loc,scale,rot=(0,0,0),m=None):
        ob=kotak(nama+'_'+n,loc,scale,m or mat,rot,parent=root)
        bv=ob.modifiers.new('bevel_cetakan','BEVEL'); bv.width=0.007; bv.segments=2
        bagian.append(ob)
        return ob
    # dudukan trapesium: depan x+-0,27 y-0,20, belakang x+-0,23 y+0,18
    vs=[(-0.27,-0.20,0.4225),(0.27,-0.20,0.4225),(0.23,0.18,0.4225),(-0.23,0.18,0.4225),
        (-0.27,-0.20,0.4625),(0.27,-0.20,0.4625),(0.23,0.18,0.4625),(-0.23,0.18,0.4625)]
    fs=[(0,1,2,3),(4,7,6,5),(0,4,5,1),(1,5,6,2),(2,6,7,3),(3,7,4,0)]
    me=bpy.data.meshes.new(nama+'_duduk'); me.from_pydata(vs,[],fs); me.update()
    duduk=jadi_objek(nama+'_duduk',me,mat,root,(0,0,0),(0,0,0))
    bv=duduk.modifiers.new('bevel_cetakan','BEVEL'); bv.width=0.008; bv.segments=2
    bagian.append(duduk)
    # bibir depan membulat (rol cetakan menyatu ke dudukan)
    rol=silinder(nama+'_bibir',(0,-0.205,0.44),0.028,0.52,mat,(0,rad(90),0),parent=root)
    bagian.append(rol)
    # rok/apron cetakan bawah dudukan (menyatukan kaki)
    kk('apron_depan',(0,-0.17,0.385),(0.48,0.035,0.11))
    kk('apron_belakang',(0,0.155,0.385),(0.42,0.035,0.11))
    for sx in (-1,1):
        kk(f'apron_samping{sx}',(sx*0.225,-0.01,0.385),(0.035,0.34,0.11))
        # kaki depan menebal melebar ke luar+depan, tapak rata
        kk(f'kaki_depan{sx}',(sx*0.245,-0.20,0.20),(0.07,0.06,0.44),(rad(-6),rad(sx*5),0))
        # kaki belakang MENYATU naik terus jadi tiang sandaran (satu cetakan)
        kk(f'kaki_tiang_belakang{sx}',(sx*0.24,0.30,0.50),(0.07,0.055,1.04),(rad(11),rad(sx*3),0))
    # sandaran: 5 bilah VERTIKAL melengkung mengikuti punggung
    for i,x in enumerate((-0.17,-0.085,0.0,0.085,0.17)):
        kk(f'bilah{i}',(x,0.30,0.72),(0.048,0.03,0.60),(rad(11),0,0))
    # rel sandaran bawah melengkung (pengikat bilah di atas dudukan)
    kk('rel_bawah',(0,0.225,0.505),(0.50,0.04,0.07),(rad(11),0,0))
    # rel atas MELENGKUNG 5 segmen busur; segmen tengah = rel_atas
    # (titik genggam bawa kursi tetap (0,0,395,1,0))
    for i,x in enumerate((-0.21,-0.105,0.0,0.105,0.21)):
        y=0.395-0.016*(abs(x)/0.21)**2; z=1.0-0.008*(abs(x)/0.21)**2
        kk('rel_atas' if i==2 else f'rel_atas{i}',(x,y,z),(0.135,0.04,0.095),
           (rad(11),0,rad(-x*55)))
    # ===== SATUKAN JADI SATU CETAKAN MULUS (tanpa sambungan) =====
    bpy.context.view_layer.update()
    dg=bpy.context.evaluated_depsgraph_get()
    bm=bmesh.new()
    for ob in bagian:
        ev=ob.evaluated_get(dg)
        me=bpy.data.meshes.new_from_object(ev,depsgraph=dg)
        me.transform(ob.matrix_world)  # root masih identitas di asal
        bm.from_mesh(me)
        bpy.data.meshes.remove(me)
    me=bpy.data.meshes.new(nama+'_badan_satu_cetakan')
    bm.to_mesh(me); bm.free()
    badan=jadi_objek(nama+'_badan_satu_cetakan',me,mat,root,(0,0,0),(0,0,0))
    for ob in bagian:
        bpy.data.objects.remove(ob,do_unlink=True)
    # voxel remesh: semua persimpangan bagian meleleh jadi satu
    # permukaan menerus berfillet (celah antar bilah 37 mm tetap
    # terbuka pada voxel 9 mm); lalu corrective smooth menghaluskan
    # tangga voxel tanpa menggeser permukaan dudukan/rel genggam
    # lebih dari ~2 mm (seat-raycast + genggaman tetap pas).
    me.remesh_voxel_size=0.008
    me.remesh_voxel_adaptivity=0.0
    bpy.ops.object.select_all(action='DESELECT')
    badan.select_set(True)
    bpy.context.view_layer.objects.active=badan
    bpy.ops.object.voxel_remesh()
    for p in badan.data.polygons: p.use_smooth=True
    cs=badan.modifiers.new('halus_cetakan','CORRECTIVE_SMOOTH')
    cs.factor=0.6; cs.iterations=8
    try: cs.use_only_smooth=True
    except Exception: pass
    wn=badan.modifiers.new('normal_cetakan','WEIGHTED_NORMAL')
    wn.weight=50
    print(f'KURSI {nama}: satu cetakan mulus, '
          f'{len(badan.data.polygons)} poligon, tanpa sambungan')
    return root
kursi_root=buat_kursi('kursi',kursi_m)
# kain lap di atas dudukan (bergerak saat dilap di animasi)
lap_kain=kotak('lap_kain',(-0.18,-0.05,0.485),(0.24,0.20,0.035),lap_m,(0,0,rad(15)),parent=kursi_root)
# tumpukan kursi warung Bu Tati (merah, konteks pembanding) kanan warung
for i in range(3):
    t=buat_kursi(f'kursi_warung{i}',bahan((0.85,0.22,0.18),0.4,60,0.08))
    t.location=(3.55,0.75,0.06+i*0.17); t.rotation_euler=(0,0,rad(-18))
KURSI_TANAH=(0.1,-1.25,0.06)  # posisi baku kursi aktor di trotoar depan warung
# ANTI-TEMBUS DUDUK (perintah bos 30 Des): permukaan dudukan dunia
# z=0,06+0,44+0,0225=0,5225. Pantat bola pusat pinggul+0,01 radius
# z 0,10 -> dasar pantat = pinggul-0,09. Pinggul duduk dikunci
# 0,5225+0,095=0,6175: pantat 5 mm DI ATAS dudukan, paha horizontal
# dasarnya 14 mm di atas dudukan, betis menekuk ke belakang di bawah
# dudukan (clear bibir depan), punggung clear sandaran. Bukan tapak
# tanah (itu yang membuat badan tenggelam di dalam kursi).
KURSI_SEAT_TOP=0.5225
DUDUK_PINGGUL_Z=KURSI_SEAT_TOP+0.115  # +oleng goyang, pantat tidak tembus dudukan
MAU_DUDUK_PINGGUL_Z=KURSI_SEAT_TOP+0.325  # pantat melayang 23 cm di atas dudukan (ragu)
# posisi root duduk: tengah dudukan digeser lokal kursi (0,+0,04),
# yaw badan = yaw kursi -8 deg (hadap sama arah kursi, kepala toleh lawan)
DUDUK_POS=(0.086,-1.40)  # lutut/sepatu clear bibir+apron depan  # lokal kursi (0,-0,10): lutut di depan bibir dudukan

# ===== TOKOH: Udin + Bu Sri (hijab khimar + rok) =====
udin=buat_karakter(dict(nama='udin',kulit=(0.95,0.83,0.69),rambut='pendek',
    penutup='helm_kuning',pakaian='rompi_neon',warna_kaos=(0.22,0.30,0.45),
    celana=(0.20,0.20,0.32),ekspresi='senyum',tinggi=0.98,gemuk=0.95))
roni=buat_karakter(dict(nama='roni',kulit=(0.87,0.64,0.47),rambut='pendek',
    penutup='helm_putih',pakaian='rompi_oranye',warna_kaos=(0.75,0.76,0.78),
    celana=(0.25,0.22,0.18),ekspresi='senyum',tinggi=1.02,gemuk=1.02))
butati=buat_karakter(dict(nama='butati',kulit=(0.95,0.76,0.61),rambut='botak',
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
    jaring('butati_hijab',32,tudung)
    jaring('butati_hijab_celah',1,
           lambda j,f: tuple(v*r for v,r in zip(tepi(f),RR if j==0 else (0.99,0.94,0.94))))
    KHIMAR=[(-0.78,0.62,0.55),(-0.95,0.78,0.68),(-1.12,0.90,0.74),
            (-1.35,0.99,0.77),(-1.60,1.05,0.76),(-1.78,1.08,0.74)]
    jaring('butati_khimar',len(KHIMAR)-1,
           lambda j,f: (KHIMAR[j][1]*math.cos(f),KHIMAR[j][0],KHIMAR[j][2]*math.sin(f)))
    lis=[(tepi(i/48*2*math.pi)[0]*RR[0]*R,-tepi(i/48*2*math.pi)[2]*RR[2]*R,
          tepi(i/48*2*math.pi)[1]*RR[1]*R) for i in range(49)]
    garis('butati_hijab_lis',lis,R*0.04,hijab_m,k.kepala,(0,0,k.pusat))
    # rok motif sampai betis (wanita rok, bukan celana)
    lathe('butati_rok',[(-0.34,0.34,0.30),(-0.12,0.30,0.26),(0.06,0.27,0.23)],
          rok_m,k.pinggul,tutup=False,tebal=0.012)
    for i in range(8):  # motif titik rok
        a=rad(i*45+12)
        bola(f'butati_rok_motif{i}',(0.035,0.035,0.035),kuning,k.pinggul,
             (0.315*math.cos(a),0.275*math.sin(a),-0.20))
pasang_hijab_khimar(butati)
chars={'udin':udin,'roni':roni,'butati':butati}
pendukung=[  # semua preset Tokoh 3D: Kurir, Si usil, Anak skate, Anak SD
 (buat_karakter(dict(nama='pembeli_antre',kulit=(0.95,0.76,0.61),rambut='pendek',
    pakaian='kaos',warna_kaos=(0.20,0.27,0.42),celana=(0.35,0.28,0.20),
    ekspresi='senyum',tinggi=0.98)),(-2.75,-0.20,55)),
 (buat_karakter(dict(nama='pembeli_meja',kulit=(0.95,0.83,0.69),rambut='jabrik',
    pakaian='kaos',warna_kaos=(0.91,0.40,0.29),celana=(0.25,0.35,0.65),
    ekspresi='tertawa',tinggi=0.90,gemuk=0.9)),(-3.35,0.55,55)),
 (buat_karakter(dict(nama='pejalan',kulit=(0.87,0.64,0.47),rambut='jabrik',
    warna_rambut=(0.85,0.30,0.30),pakaian='kaos',warna_kaos=(0.96,0.77,0.13),
    celana=(0.22,0.22,0.25),ekspresi='senyum')),(-3.9,-1.95,90)),
 (buat_karakter(dict(nama='anak_kecil',kulit=(0.95,0.83,0.69),rambut='pendek',
    pakaian='kaos',warna_kaos=(0.97,0.97,0.97),celana=(0.72,0.19,0.23),
    ekspresi='tertawa',tinggi=0.68,gemuk=0.82)),(-3.6,-1.85,35)),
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
    elif nama=='jatuh':  # JATUH PENUH terbaring (root dipitch -72 di loop)
        p['pinggang']=(-8,0,6); p['kepala']=(-14,8,0)
        p['kaki']={1:(38,24,0),-1:(18,10,0)}
        for s in (-1,1):
            p['lengan'][s]=((s*(k.w+0.20),0.34,k.torso_h*0.05),(s,0.9,0.3),'buka')
    elif nama=='tepuk':
        for s in (-1,1):
            p['lengan'][s]=((s*0.09,-0.46,k.torso_h*0.85),(s,0.4,-0.3),'buka')
        p['kepala']=(0,7,0)
    elif nama=='bawa_kursi':  # GENGGAMAN PAS: dua tangan menggenggam
        # rel_atas kursi (titik genggam x=+-0,20 di rel), kursi miring
        # -25 deg jauh di depan (kursi_transform 'dibawa' dihitung dari
        # titik pergelangan ini), jari kepal melingkari rel.
        for s in (-1,1):
            p['lengan'][s]=((s*0.20,-0.48,0.355),(s,0.6,0.1),'kepal')
        p['pinggang']=(4,0,0); p['kepala']=(6,0,0)
    elif nama=='lap':  # membungkuk di samping kursi, tangan kanan
        # MENEMPEL kain lap di sudut barat dudukan (target dihitung
        # dari posisi kain dunia), tangan kiri di pinggang belakang
        p['pinggang']=(26,0,-6); p['kepala']=(18,0,8)
        p['lengan'][1]=((0.29,-0.11,0.215),(1,0.7,0.3),'buka')
        p['lengan'][-1]=((-k.w-0.10,0.10,k.torso_h*0.25),(-1,0.6,0),'buka')
    elif nama=='duduk_kursi':  # duduk DI ATAS kursi: paha horizontal
        # menempel dudukan, betis menekuk ke belakang di bawah
        # depan dudukan, tangan di atas paha, pinggul dikunci seat-raycast
        p['kaki']={1:(90,86,0),-1:(90,86,0)}; p['pinggang']=(4,0,0); p['kepala']=(0,0,6)
        p['duduk_z']=DUDUK_PINGGUL_Z
        for s in (-1,1):
            p['lengan'][s]=((s*0.17,-0.26,0.16),(s,0.6,0.2),'buka')
    elif nama=='mau_duduk':  # setengah duduk ragu: pantat melayang
        # 23 cm DI ATAS dudukan (bukan di dalamnya), tangan di lutut
        p['kaki']={1:(78,86,0),-1:(78,86,0)}; p['pinggang']=(18,0,0); p['kepala']=(10,0,-10)
        p['duduk_z']=MAU_DUDUK_PINGGUL_Z
        for s in (-1,1):
            p['lengan'][s]=((s*0.17,-0.27,0.14),(s,0.7,0.3),'buka')
    elif nama=='mundur':  # berdiri menjauh kaget, tangan menolak
        p['pinggang']=(-12,0,4); p['kepala']=(-6,0,14)
        p['kaki']={1:(28,14,0),-1:(-18,8,0)}
        for s in (-1,1):
            S=k.bahu[s].location; d=Vector((s*0.4,-0.85,0.35)).normalized()
            p['lengan'][s]=(S+d*L*0.9,(s,0.6,-0.3),'buka')
    elif nama=='pinggang_sakit':  # tangan ke pinggang bawah
        for s in (-1,1):
            p['lengan'][s]=((s*(k.w+0.10),0.22,k.torso_h*0.22),(s*1.2,0.8,0.4),'buka')
        p['pinggang']=(10,0,5); p['kepala']=(8,0,-8)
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
 ('kursi_',(0.9,0.10)),('kursi_warung',(0.85,0.12)),('motor_',(1.0,0.08)),
 ('udin_kubah',(0.9,0.08)),('roni_kubah',(0.9,0.08)),('udin_bibir_helm',(0.9,0.08)),
 ('roni_bibir_helm',(0.9,0.08)),('hub',(0.7,0.12)),('spoke',(0.7,0.12)),('kaki_meja_telur',(0.7,0.12))]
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

def P(x,y,yaw=0): return (x,y,yaw)
# Posisi baku: kursi aktor tengah depan (0.1,-1.25), Udin kiri kursi,
# Roni kanan, Bu Tati samping gerobak kanan. Dialog berhadapan:
# 'hadap' per tokoh = nama lawan / 'kursi' / 'kamera'; badan+toleh
# kepala ke target (total maks 65 deg, wajah 3/4 terbaca).
U=P(-0.95,-1.35); R=P(1.25,-1.72); B=P(2.45,-1.15)
def SH(baris,framing,lens,pos,pose,eks,kursi,cam,tgt,hadap=None):
    return dict(baris=baris,framing=framing,lens=lens,pos=pos,pose=pose,
                eks=eks,kursi=kursi,cam=cam,tgt=tgt,hadap=hadap or {})
# kursi state: dibawa/angkat (di depan Udin), tanah, lap, goyang, miring
SHOTS=[
 SH((1,2),'wide pembuka kota: Udin BAWA kursi biru masuk, Roni tunjuk kaget',30,
   {'udin':P(-2.3,-1.35),'roni':R,'butati':B},
   {'udin':'bawa_kursi','roni':'tunjuk','butati':'pinggang'},
   {'udin':'senyum','roni':'kaget','butati':'senyum'},'dibawa',
   (0.0,-7.0,2.6),(0.0,0.2,1.2),{'udin':'roni','roni':'udin','butati':'udin'}),
 SH((3,4),'medium: kursi dibawa jelas, peralatan kerja',46,
   {'udin':P(-1.15,-1.45),'roni':P(0.95,-1.72),'butati':B},
   {'udin':'bawa_kursi','roni':'tunjuk_bawah','butati':'pinggang'},
   {'udin':'senyum','roni':'kaget','butati':'senyum'},'dibawa',
   (-0.6,-5.2,1.9),(-0.5,-0.6,1.05),{'udin':'roni','roni':'kursi','butati':'udin'}),
 SH((5,6),'Udin LETAKKAN kursi, pegang pinggang: pinggang punya pendapat',46,
   {'udin':U,'roni':R,'butati':B},
   {'udin':'pinggang_sakit','roni':'tunjuk','butati':'pinggang'},
   {'udin':'kaget','roni':'senyum','butati':'senyum'},'tanah',
   (-2.9,-5.0,2.0),(-0.2,-0.5,1.05),{'udin':'roni','roni':'udin','butati':'udin'}),
 SH((7,8),'Bu Tati samping gerobak: warung sudah ada kursi, kenapa bawa sendiri',48,
   {'udin':U,'roni':P(1.15,-1.75),'butati':P(2.45,-1.15)},
   {'udin':'serah','roni':'silang','butati':'tegas'},
   {'udin':'senyum','roni':'senyum','butati':'kaget'},'tanah',
   (-0.5,-6.2,2.05),(0.8,-0.7,1.1),{'udin':'butati','roni':'butati','butati':'udin'}),
 SH((9,10),'TRIGGER kursi: CLOSE-UP kursi plastik biru kinclong, kursi pribadi beda',52,
   {'udin':U,'roni':R,'butati':P(2.45,-1.15)},
   {'udin':'tunjuk_bawah','roni':'mikir','butati':'pinggang'},
   {'udin':'senyum','roni':'senyum','butati':'senyum'},'tanah',
   (0.1,-3.1,1.35),(0.1,-1.1,0.62),{'udin':'kursi','roni':'kursi','butati':'kursi'}),
 SH((11,12),'Udin LAP kursi sayang: tahu riwayat hidupnya',50,
   {'udin':P(-0.45,-1.30),'roni':R,'butati':B},
   {'udin':'lap','roni':'tunjuk','butati':'tepuk'},
   {'udin':'senyum','roni':'kaget','butati':'tertawa'},'lap',
   (1.6,-4.6,1.8),(-0.1,-1.0,0.8),{'udin':'kursi','roni':'udin','butati':'udin'}),
 SH((13,14),'Bu Tati kaget tertawa, Roni: takut dicuri?',46,
   {'udin':U,'roni':R,'butati':P(2.45,-1.15)},
   {'udin':'silang','roni':'tunjuk','butati':'angkat2'},
   {'udin':'senyum','roni':'senyum','butati':'tertawa'},'tanah',
   (0.5,-6.4,2.15),(0.5,-0.4,1.1),{'udin':'roni','roni':'udin','butati':'udin'}),
 SH((15,16),'Udin tolak: bukan. Roni mikir: takut patah?',50,
   {'udin':U,'roni':P(1.05,-1.72),'butati':B},
   {'udin':'tolak','roni':'mikir','butati':'pinggang'},
   {'udin':'senyum','roni':'senyum','butati':'senyum'},'tanah',
   (-1.8,-4.8,1.9),(0.0,-0.7,1.05),{'udin':'roni','roni':'udin','butati':'roni'}),
 SH((17,18),'bukan juga — Bu Tati: jangan-jangan warisan keluarga?',48,
   {'udin':U,'roni':R,'butati':P(2.45,-1.15)},
   {'udin':'tolak','roni':'silang','butati':'tunjuk'},
   {'udin':'senyum','roni':'senyum','butati':'kaget'},'tanah',
   (-1.2,-5.6,2.05),(0.7,-0.6,1.05),{'udin':'butati','roni':'butati','butati':'udin'}),
 SH((19,20),'warisan pengalaman: Udin tunjuk kursi, Roni tanya',48,
   {'udin':U,'roni':R,'butati':B},
   {'udin':'tunjuk_bawah','roni':'tunjuk','butati':'pinggang'},
   {'udin':'senyum','roni':'kaget','butati':'senyum'},'tanah',
   (-0.4,-5.6,2.0),(0.2,-0.6,1.0),{'udin':'kursi','roni':'udin','butati':'udin'}),
 SH((21,22),'cerita kursi goyang: Udin DUDUK kursi OLENG goyang, cerita',50,
   {'udin':P(*DUDUK_POS),'roni':P(1.1,-1.72),'butati':B},
   {'udin':'duduk_kursi','roni':'mikir','butati':'pinggang'},
   {'udin':'kaget','roni':'senyum','butati':'senyum'},'goyang',
   (-2.4,-4.7,1.85),(-0.1,-0.9,0.9),{'udin':'roni','roni':'udin','butati':'udin'}),
 SH((23,24),'lima detik belajar terbang: kursi ROBOH, Udin jatuh terbaring penuh',44,
   {'udin':P(-0.55,-2.05),'roni':R,'butati':P(2.45,-1.15)},
   {'udin':'jatuh','roni':'angkat2','butati':'kepala'},
   {'udin':'kaget','roni':'kaget','butati':'kaget'},'miring',
   (0.2,-6.2,2.2),(0.2,-0.8,0.9),{'udin':'roni','roni':'udin','butati':'udin'}),
 SH((25,26),'bukan cuma itu — Bu Tati: ada lagi? Udin lap lagi',48,
   {'udin':P(-0.45,-1.30),'roni':R,'butati':P(2.45,-1.15)},
   {'udin':'lap','roni':'silang','butati':'tunjuk'},
   {'udin':'senyum','roni':'senyum','butati':'kaget'},'lap',
   (-1.4,-5.6,2.0),(0.5,-0.8,1.0),{'udin':'kursi','roni':'udin','butati':'udin'}),
 SH((27,28),'menemani tiga proyek: Udin hitung jari, Roni kagum',48,
   {'udin':U,'roni':R,'butati':B},
   {'udin':'hitung','roni':'tepuk','butati':'pinggang'},
   {'udin':'senyum','roni':'tertawa','butati':'senyum'},'tanah',
   (-2.7,-5.0,2.0),(0.0,-0.6,1.05),{'udin':'roni','roni':'udin','butati':'udin'}),
 SH((29,30),'istirahat DUDUK di kursi sendiri, Bu Tati: terus kalau kerja?',46,
   {'udin':P(*DUDUK_POS),'roni':R,'butati':P(2.45,-1.15)},
   {'udin':'duduk_kursi','roni':'silang','butati':'tunjuk'},
   {'udin':'senyum','roni':'senyum','butati':'kaget'},'tanah',
   (0.3,-5.8,2.0),(0.4,-0.7,0.95),{'udin':'butati','roni':'udin','butati':'udin'}),
 SH((31,32),'Udin berdiri tinggalkan kursi: masa ikut kerja, Roni tertawa',46,
   {'udin':U,'roni':R,'butati':B},
   {'udin':'tunjuk_bawah','roni':'tertawa','butati':'tepuk'},
   {'udin':'senyum','roni':'tertawa','butati':'tertawa'},'tanah',
   (-0.5,-5.8,2.05),(0.2,-0.6,1.05),{'udin':'kursi','roni':'udin','butati':'roni'}),
 SH((33,34),'Roni mendekat minta pinjam kursi, Udin: hati-hati',50,
   {'udin':U,'roni':P(0.85,-1.72),'butati':B},
   {'udin':'tolak','roni':'serah','butati':'pinggang'},
   {'udin':'kaget','roni':'senyum','butati':'senyum'},'tanah',
   (-2.0,-4.7,1.9),(0.0,-0.8,1.0),{'udin':'roni','roni':'kursi','butati':'roni'}),
 SH((35,36),'Roni MAU DUDUK setengah, Udin tahan: kursi ada pemiliknya',50,
   {'udin':P(-0.8,-1.5),'roni':P(*DUDUK_POS),'butati':P(2.45,-1.15)},
   {'udin':'angkat2','roni':'mau_duduk','butati':'kepala'},
   {'udin':'kaget','roni':'senyum','butati':'kaget'},'tanah',
   (1.9,-4.5,1.85),(0.2,-0.9,0.9),{'udin':'roni','roni':'udin','butati':'roni'}),
 SH((37,38),'Roni BERDIRI MENJAUH kaget: ya kamu pemiliknya — bukan saya',48,
   {'udin':U,'roni':P(1.75,-1.75),'butati':B},
   {'udin':'tolak','roni':'mundur','butati':'pinggang'},
   {'udin':'senyum','roni':'kaget','butati':'senyum'},'tanah',
   (0.6,-6.0,2.1),(0.4,-0.7,1.05),{'udin':'roni','roni':'udin','butati':'roni'}),
 SH((39,40),'CLOSE-UP kursi: terus siapa? Pak RT!',54,
   {'udin':U,'roni':P(1.45,-1.72),'butati':P(2.45,-1.15)},
   {'udin':'tunjuk_bawah','roni':'kepala','butati':'angkat2'},
   {'udin':'senyum','roni':'kaget','butati':'kaget'},'tanah',
   (0.15,-3.3,1.5),(0.1,-1.05,0.7),{'udin':'kursi','roni':'kursi','butati':'kursi'}),
 SH((41,43),'pinjam pos ronda sampai malam, Bu Tati kaget besar',46,
   {'udin':U,'roni':P(1.35,-1.72),'butati':P(2.45,-1.15)},
   {'udin':'hitung','roni':'angkat2','butati':'angkat2'},
   {'udin':'senyum','roni':'kaget','butati':'kaget'},'tanah',
   (-2.8,-5.2,2.1),(0.2,-0.5,1.1),{'udin':'roni','roni':'udin','butati':'udin'}),
 SH((44,46),'closing wide: kursi lembur, semua tertawa lambai+mobil+skyline',30,
   {'udin':P(-1.15,-1.6),'roni':P(1.45,-1.72),'butati':B},
   {'udin':'lambai','roni':'tertawa','butati':'lambai'},
   {'udin':'tertawa','roni':'tertawa','butati':'tertawa'},'tanah',
   (-0.4,-8.4,3.3),(0.1,0.7,1.2),{'udin':'kamera','roni':'kamera','butati':'kamera'}),
]

def kursi_transform(sh):
    """(loc,rot_deg) kursi aktor per state shot."""
    st=sh['kursi']; ux,uy,_=sh['pos']['udin']
    if st=='dibawa':
        # GENGGAMAN PAS rel_atas: Udin yaw badan 35 deg (hadap Roni),
        # pergelangan target lokal (+-0,20,-0,48) z dunia 0,854.
        # Kursi yaw 35 sama arah badan, miring -25 deg (sandaran ke
        # tangan, dudukan+kaki menjulur ke depan bawah, clear kepala
        # besar + clear tanah): titik genggam rel_atas lokal kursi
        # (+-0,20,0,395,1,0) -> rel pusat kursi (+-0,20,0,781,0,739),
        # jadi pusat kursi rel root Udin (0,-1,191) z 0,115.
        return (ux+0.683,uy-0.975,0.115),(-25,0,35)
    if st=='lap': return KURSI_TANAH,(0,0,-8)
    if st=='goyang': return KURSI_TANAH,(0,11,-8)  # oleng jelas, satu sisi kaki terangkat
    if st=='miring': return (-0.02,-1.30,0.17),(0,68,-18)  # roboh di samping Udin terbaring  # ROBOH miring penuh ke samping bersama karakter
    return KURSI_TANAH,(0,0,-8)

# ===== PATEN SEMUA KENDARAAN 10 istilah (bos 30 Des) + toon outline =====
for _ob in mobil+motor:  # Subdivision Surfaces bodi/kabin/perisai/jok
    if any(k in _ob.name for k in ('bodi','kabin','atap','perisai','jok','dek')):
        _sd=_ob.modifiers.new('subdiv','SUBSURF'); _sd.levels=2; _sd.render_levels=2
        _bv=_ob.modifiers.new('bevel','BEVEL'); _bv.width=0.03; _bv.segments=3
# Panel Gaps: garis celah pintu/kap gelap tipis di bodi
_gap=bahan((0.05,0.05,0.06),0.7,40,0.05)
for _x in (-0.55,0.35):
    for _sy in (-0.585,0.585):
        mkotak(f'panel_gap{_x}{_sy}',(_x,_sy,0.62),(0.018,0.012,0.5),_gap)
mkotak('panel_gap_kap',(0.72,0,0.90),(0.018,1.1,0.012),_gap)
# Cabin Detail: jok + setir di dalam kabin (kaca Refraction)
_jok=bahan((0.25,0.18,0.14),0.9,60,0.2)
for _sy in (-0.28,0.28):
    mkotak(f'jok{_sy}',(-0.25,_sy,0.95),(0.45,0.42,0.12),_jok)
    mkotak(f'jok_sandar{_sy}',(-0.48,_sy,1.12),(0.12,0.42,0.42),_jok)
mkotak('dasbor',(0.42,0,1.02),(0.18,1.0,0.14),_gap)
_setir=silinder('setir',(0.30,-0.28,1.08),0.16,0.035,_gap,(0,rad(70),0),parent=mobil_root)
for _ob in mobil+motor:
    if any(k in _ob.name for k in ('kabin','kaca_depan','spion','lampu_depan')):  # Refraction kaca
        for _slot in _ob.material_slots:
            _m=_slot.material
            if _m and _m.use_nodes:
                _b=next((n for n in _m.node_tree.nodes if n.type=='BSDF_PRINCIPLED'),None)
                if _b:
                    for _k in ('Transmission Weight','Transmission'):
                        if _k in _b.inputs: _b.inputs[_k].default_value=0.85
                    if 'IOR' in _b.inputs: _b.inputs['IOR'].default_value=1.45
# Wheel Detail sudah spoke+hub; Emissive Lights lampu; Contact Shadow
# AO bawah ban; Suspension Travel di animasi (bodi naik-turun);
# Motion Blur render:
# PATEN kesan ngebut (31 Des): shutter 0,75 (kisaran sinematik 0,5-1,0)
# agar latar/roda kabur searah gerak saat kendaraan lewat.
sc.render.use_motion_blur=True; sc.render.motion_blur_shutter=0.75
# Light trails + speed lines + debu ban (parent kendaraan: hanya
# terlihat saat lewat, ikut parkir bawah tanah saat tidak lewat).
_trail_m=bahan((1.0,0.25,0.15),0.4,40,0.02,emisi=2.2)
_trail_k=bahan((1.0,0.9,0.55),0.4,40,0.02,emisi=1.8)
for _tm in (_trail_m,_trail_k):  # trail tembus pandang, bukan balok padat
    _b=next((n for n in _tm.node_tree.nodes if n.type=='BSDF_PRINCIPLED'),None)
    if _b and 'Alpha' in _b.inputs: _b.inputs['Alpha'].default_value=0.32
    try: _tm.surface_render_method='BLENDED'
    except Exception: pass
_debu_m=bahan((0.72,0.66,0.58),1.0,25,0.0,ao=False)
for _sy in (-0.34,0.34):  # mobil +X: trail memanjang ke belakang (-X)
    kotak(f'mobil_trail{_sy}',(-1.95,_sy,0.68),(1.35,0.05,0.03),_trail_m,parent=mobil_root)
    bola(f'mobil_debu{_sy}',(0.55,0.22,0.16),_debu_m,mobil_root,(-1.35,_sy*1.5,0.16))
for _i,_dz in enumerate((0.0,0.22,-0.18)):  # motor -X: trail ke +X
    kotak(f'motor_trail{_i}',(1.45,0,0.66+_dz),(1.25,0.035,0.025),_trail_m if _i==0 else _trail_k,parent=motor_root)
bola('motor_debu',(0.5,0.2,0.15),_debu_m,motor_root,(1.0,0.1,0.15))
bola('motor_asap',(0.65,0.14,0.11),_debu_m,motor_root,(1.25,0.24,0.32))
# Radial-blur pelek: cakram tipis tembus pandang di sisi luar roda
# (putaran cepat terbaca mulus, spoke tidak patah-patah).
_radial=bahan((0.75,0.78,0.82),0.35,40,0.0,ao=False)
for _slot_m in [_radial]:
    _b=next((n for n in _slot_m.node_tree.nodes if n.type=='BSDF_PRINCIPLED'),None)
    if _b and 'Alpha' in _b.inputs: _b.inputs['Alpha'].default_value=0.28
try: _radial.surface_render_method='BLENDED'
except Exception: pass
for _wx in (-0.85,0.85):
    _d=lathe(f'mobil_radial{_wx}',[(-0.02,0.30,0.30),(0.02,0.30,0.30)],_radial,mobil_root,(_wx,-0.70,0.34))
    _d.rotation_euler=(rad(90),0,0)
for _wx in (-0.66,0.62):
    _d=lathe(f'motor_radial{_wx}',[(-0.015,0.23,0.23),(0.015,0.23,0.23)],_radial,motor_root,(_wx,-0.09,0.26))
    _d.rotation_euler=(rad(90),0,0)
# Toon outline hitam ~3px (perintah 2): Freestyle silhouette saja
sc.render.use_freestyle=True
_vl=bpy.context.view_layer; _vl.use_freestyle=True
_fs=_vl.freestyle_settings; _fs.mode='SCRIPT'
try:
    _ls=_fs.linesets.active or _fs.linesets.new('outline')
    _ls.select_silhouette=True; _ls.select_border=True
    _ls.select_crease=False; _ls.select_edge_mark=False
    _ls.linestyle.color=(0.02,0.02,0.02); _ls.linestyle.thickness=2.2
except Exception as e: print('FREESTYLE_GAGAL',e)
outdir=os.path.join(BASE,'stills'); os.makedirs(outdir,exist_ok=True)
only=[int(x) for x in os.environ.get('SHOTS','').split(',') if x]
for idx,sh in enumerate(SHOTS,1):
    if only and idx not in only: continue
    kloc,krot=kursi_transform(sh)
    kursi_root.location=kloc; kursi_root.rotation_euler=tuple(rad(a) for a in krot)
    lap_kain.location=(-0.18,-0.05,0.485)
    lap_kain.scale=(1,1,1) if sh['kursi']=='lap' else (0.001,0.001,0.001)
    for nm,k in chars.items():
        x,y,_=sh['pos'][nm]
        tgt_nm=sh['hadap'].get(nm,'udin' if nm!='udin' else 'roni')
        if tgt_nm=='kursi': tgt=kloc[:2]
        elif tgt_nm=='kamera': tgt=(0.0,-6.0)
        else: tgt=sh['pos'][tgt_nm][:2]
        mau=math.degrees(math.atan2(tgt[0]-x,-(tgt[1]-y)))
        total=max(-65.0,min(65.0,mau)); yaw=max(-28.0,min(28.0,total*0.45))
        toleh=max(-37.0,min(37.0,total-yaw))
        if sh['pose'][nm] in ('duduk_kursi','mau_duduk'):
            # badan sejajar arah kursi (-8 deg) agar pantat/paha tepat
            # di atas dudukan; kepala tetap toleh ke lawan bicara
            yaw=-8.0; toleh=max(-37.0,min(37.0,total-yaw))
        zz=0.06
        k.root.location=(x,y,zz); k.root.rotation_euler=(0,0,rad(yaw))
        set_ekspresi(k,sh['eks'][nm])
        _p=pose_custom(k,sh['pose'][nm])
        _ax,_ay,_az=_p['kepala']; _p['kepala']=(_ax,_ay,max(-55.0,min(55.0,toleh+_az*0.3)))
        terapkan_pose(k,_p)
        if sh['kursi']=='goyang' and sh['pose'][nm]=='duduk_kursi':
            k.root.rotation_euler=(0,rad(8),rad(yaw))  # badan ikut oleng kursi
        if sh['pose'][nm]=='jatuh':  # terbaring penuh di tanah
            k.root.rotation_euler=(rad(-72),0,rad(yaw)); k.root.location=(x,y,0.10)
    siklus=['lambai','tunjuk','jalan','tepuk','mikir','pinggang','angkat2','silang']
    for j,(k,(x,y,yaw)) in enumerate(pendukung):
        px=x+(0.55*((idx+j)%5)-1.1) if k.cfg['nama']=='pejalan' else x
        k.root.location=(px,y,0.06); k.root.rotation_euler=(0,0,rad(yaw))
        terapkan_pose(k,pose_custom(k,siklus[(idx+j*2)%len(siklus)]))
    mobil_x=[-2.6,5.4,-5.2,4.9,5.5,-4.8,5.3,-5.0,4.8,-5.4,5.1,-4.6,5.5,-5.1,5.0,-5.3,3.6,-4.7,5.4,-5.5,4.8,-2.9][idx-1]
    mobil_root.location=(mobil_x,-4.7,0.03)
    for poros in roda_mobil: poros.rotation_euler=(0,-mobil_x/0.34,0)
    # motor SESEKALI lewat jalur berlawanan (shot tertentu saja,
    # selebihnya parkir di bawah tanah luar frame)
    motor_x=[1.9,None,None,None,None,None,None,2.0,None,None,
             None,None,-2.0,None,None,None,1.9,None,None,None,
             None,0.9][idx-1]
    if motor_x is None:
        motor_root.location=(30,-3.85,-3)
    else:
        motor_root.location=(motor_x,-3.85,0.03)
        for poros in roda_motor: poros.rotation_euler=(0,-motor_x/0.26,0)
    cam.lens=sh['lens']
    camob.location=sh['cam']
    camob.rotation_euler=(Vector(sh['tgt'])-Vector(sh['cam'])).to_track_quat('-Z','Y').to_euler()
    bpy.context.view_layer.update()
    if audit:
        try:
            duduk=tuple(nm+'_root' for nm in chars if sh['pose'][nm] in ('duduk_kursi','mau_duduk','jatuh'))
            temuan=audit.audit_shot(karakter=[nm+'_root' for nm in chars]+
                [k.cfg['nama']+'_root' for k,_ in pendukung],
                kamera=camob,duduk=duduk,label=f'shot{idx:02d}')
            print(f'AUDIT shot{idx:02d} [{sh["framing"]}]:',temuan if temuan else 'BERSIH')
        except Exception as e: print(f'AUDIT shot{idx:02d} GAGAL',e)
    sc.render.filepath=os.path.join(outdir,f'shot-{idx:02d}.png')
    bpy.ops.render.render(write_still=True)
    print('STILL',idx,sh['framing'],'selesai',flush=True)
print('SEMUA STILL SELESAI')
