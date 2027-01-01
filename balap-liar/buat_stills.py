# buat_stills.py — Balap Liar Dimas: 9 still vertikal 720x1280
# Naskah ChatGPT (anak durhaka balap liar). Tokoh 3D (karakter_v2
# kursi-plastik), NMAX QENNAN GLB Claude v3 foto varian warna
# (1 motor 1 warna, QENNAN hologram + pelindung knalpot), dunia kota
# ruko + pohon TreeGen kelapa, semua paten: Procedural Noise/Bump/
# Roughness/AO/Directional Shadow/Coating/Lighting 3 titik/Emissive
# Bloom + paten kendaraan + audit anti-tembus tiap shot.
import bpy, bmesh, math, os, sys, random
from mathutils import Vector
BASE = os.path.dirname(os.path.abspath(__file__))
KP = os.path.expanduser('~/workspace/video-kursi-plastik')
src = open(os.path.join(KP, 'karakter_v2.py')).read().replace('\nmain()\n', '\n')
exec(compile(src, 'karakter_v2', 'exec'), globals())

NMAX_GLB = os.path.expanduser('~/workspace/browser_downloads/sess-2489464789/'
    'browser-download-20261230T203752.938529614Z-2-nmax_repaint_glossy_v3_foto.glb')
KELAPA_GLB = os.path.expanduser('~/workspace/tes-treegen-filament/kelapa.glb')
OUT = os.path.join(BASE, 'stills'); os.makedirs(OUT, exist_ok=True)
bersihkan()
_cache_glb={}
NMAX_BLEND=os.path.expanduser('~/workspace/browser_downloads/sess-2489464789/'
    'browser-download-20261230T203748.455050158Z-1-nmax_repaint_glossy_v3_foto.blend')
KELAPA_BLEND=os.path.join(BASE,'aset','kelapa.blend')
for _path,_blend in ((KELAPA_GLB,KELAPA_BLEND),(NMAX_GLB,NMAX_BLEND)):
    _sebelum=set(bpy.data.objects)
    with bpy.data.libraries.load(_blend,link=False) as (_dari,_ke):
        _ke.objects=list(_dari.objects)
    _templat=[]
    for _o in _ke.objects:
        if _o is None: continue
        if _o.type in ('LIGHT','CAMERA') or _o.name.startswith(('Lantai','RigLampu')):
            continue
        bpy.context.scene.collection.objects.link(_o)
        _o.hide_render=True; _o.hide_viewport=True
        if _o.parent is None: _o.location=(0,0,-50)
        _templat.append(_o)
    _cache_glb[_path]=_templat
    print('PRELOAD',os.path.basename(_blend),len(_templat))
sys.path.insert(0, os.path.expanduser('~/workspace/audit-anti-tembus'))
try:
    import audit_anti_tembus as audit
except Exception as e:
    audit = None; print('AUDIT_IMPORT_GAGAL', e)

# ---------- material (bahan() = 5 paten render) ----------
aspal   = bahan((0.13,0.13,0.15),0.95,7,0.45)
paving  = bahan((0.60,0.55,0.48),0.92,5,0.5)
beton   = bahan((0.78,0.76,0.72),0.8,6,0.4)
beton2  = bahan((0.55,0.53,0.50),0.85,6,0.45)
putih   = bahan((0.96,0.96,0.94),0.65,40,0.08)
kuning  = bahan((0.98,0.78,0.10),0.55,40,0.1)
coklat  = bahan((0.45,0.30,0.18),0.9,9,0.4)
kayu    = bahan((0.58,0.38,0.20),0.88,14,0.5)
merah   = bahan((0.85,0.22,0.18),0.5,50,0.1)
hijau_m = bahan((0.18,0.55,0.28),0.8,60,0.15)
biru_m  = bahan((0.15,0.35,0.80),0.5,50,0.1)
hitam   = bahan((0.08,0.08,0.09),0.7,40,0.1)
baja    = bahan((0.68,0.71,0.75),0.16,18,0.12)
dinding = bahan((0.92,0.85,0.70),0.9,6,0.35)
dinding2= bahan((0.75,0.82,0.88),0.9,6,0.35)
lantai_m= bahan((0.70,0.58,0.44),0.85,8,0.4)
hijab_m = bahan((0.20,0.55,0.45),0.95,95,0.3)   # khimar hijau toska kusam
rok_m   = bahan((0.45,0.25,0.45),0.95,85,0.3)
lampu_m = bahan((1.0,0.85,0.55),0.4,40,0.0,emisi=3.0,ao=False)
jendela_m=bahan((1.0,0.80,0.45),0.4,40,0.0,emisi=1.6,ao=False)
uang_m  = bahan((0.35,0.75,0.40),0.8,60,0.1)
gorengan_m=bahan((0.85,0.55,0.20),0.7,70,0.25)
spanduk_m=bahan((0.90,0.25,0.20),0.85,90,0.2)
teks_m  = bahan((1,1,1),0.6,60,0.05,emisi=0.4,ao=False)

def kotak(nama,loc,scale,mat,rot=(0,0,0),parent=None,bevel=0.0):
    bm=bmesh.new(); bmesh.ops.create_cube(bm,size=1)
    for v in bm.verts: v.co.x*=scale[0]; v.co.y*=scale[1]; v.co.z*=scale[2]
    me=bpy.data.meshes.new(nama); bm.to_mesh(me); bm.free()
    ob=jadi_objek(nama,me,mat,parent,loc,rot)
    if bevel:
        bv=ob.modifiers.new('bevel','BEVEL'); bv.width=bevel; bv.segments=2
    return ob
def silinder(nama,loc,r,h,mat,rot=(0,0,0),parent=None):
    ob=lathe(nama,[(-h/2,r,r),(h/2,r,r)],mat,parent,(0,0,0))
    ob.location=loc; ob.rotation_euler=rot; return ob
def teks(nama,isi,loc,ukuran,mat,rot=(rad(90),0,0),parent=None):
    cu=bpy.data.curves.new(nama,'FONT'); cu.body=isi; cu.size=ukuran
    cu.align_x='CENTER'; cu.align_y='CENTER'; cu.extrude=0.01
    cu.materials.append(mat)
    return pasang(bpy.data.objects.new(nama,cu),parent,loc,rot)
def cahaya(nama,jenis,loc,energi,warna=(1,0.85,0.6),rot=(0,0,0),sudut=None):
    li=bpy.data.lights.new(nama,jenis); li.energy=energi; li.color=warna
    if jenis=='SUN': li.angle=rad(0.8)
    if jenis=='POINT': li.shadow_soft_size=0.08
    if jenis=='SPOT':
        li.spot_size=rad(sudut or 50); li.spot_blend=0.4; li.shadow_soft_size=0.05
    return pasang(bpy.data.objects.new(nama,li),None,loc,rot)
def srgb(c):
    return tuple((x/12.92 if x<=0.04045 else ((x+0.055)/1.055)**2.4) for x in c)+(1.0,)

# ---------- NMAX QENNAN (depan +X, knalpot sisi -Y) ----------
def preload_glb():
    """Import semua GLB SEBELUM ada kurva FONT (FONT merusak import
    GLTF berikutnya di Blender 4.5) dan sebelum duplikat apa pun."""
    for path in (KELAPA_GLB,NMAX_GLB):
        sebelum=set(bpy.data.objects)
        bpy.ops.import_scene.gltf(filepath=path)
        templat=[o for o in bpy.data.objects if o not in sebelum]
        for o in templat:
            o.hide_render=True; o.hide_viewport=True
            o.location=(0,0,-50)
        _cache_glb[path]=templat
        print('PRELOAD',os.path.basename(path),len(templat))
def impor_glb(path):
    """Duplikat linked-data dari templat preload."""
    peta={}
    for o in _cache_glb[path]:
        c=o.copy()  # mesh linked, material ikut
        bpy.context.scene.collection.objects.link(c)
        c.hide_render=False; c.hide_viewport=False
        peta[o]=c
    for o,c in peta.items():
        if o.parent in peta:
            c.parent=peta[o.parent]
            c.matrix_parent_inverse=o.matrix_parent_inverse.copy()
        else:
            c.parent=None; c.location=(0,0,0)
    return list(peta.values()), False

def muat_nmax(nama,loc,warna,yaw=0.0,roll=0.0):
    mat_sebelum=set(bpy.data.materials)
    baru,pertama=impor_glb(NMAX_GLB)
    if not pertama:
        # material duplikat agar warna varian tidak menimpa motor lain
        for o in baru:
            if o.type=='MESH' and o.data:
                o.data=o.data.copy()
                for i,slot in enumerate(o.material_slots):
                    if slot.material:
                        slot.material=slot.material.copy()
    else:
        for o in baru:
            o.hide_render=False; o.hide_viewport=False
    root=sendi(nama+'_root',None,loc)
    root.rotation_euler=(rad(roll),0,rad(yaw))
    for o in baru:
        if o.parent is None:
            o.parent=root
    for m in bpy.data.materials:
        if pertama and m in mat_sebelum: continue
        if not pertama and not any(m is s.material for o in baru
                                   if o.type=='MESH' for s in o.material_slots):
            continue
        if not m.use_nodes: continue
        for n in m.node_tree.nodes:
            if n.type!='BSDF_PRINCIPLED': continue
            if m.name.startswith('Cat') or m.name.startswith('Perak'):
                n.inputs['Base Color'].default_value=srgb(warna)  # 1 motor 1 warna
                if 'Coat Weight' in n.inputs: n.inputs['Coat Weight'].default_value=1.0
                if 'Clearcoat' in n.inputs: n.inputs['Clearcoat'].default_value=1.0
            if m.name.startswith(('DRL','Proyektor')):
                k='Emission Color' if 'Emission Color' in n.inputs else 'Emission'
                n.inputs[k].default_value=(1,0.95,0.85,1)
                if 'Emission Strength' in n.inputs: n.inputs['Emission Strength'].default_value=2.5
    # Contact Shadow di bawah ban
    bola(nama+'_bayang_kontak',(1.0,0.30,0.012),
         bahan((0.04,0.04,0.04),1.0,20,0.0,ao=False),root,(0,0,0.012))
    bpy.context.view_layer.update()
    return root

def muat_kelapa(nama,loc,skala=0.42,yaw=0.0):
    baru,_=impor_glb(KELAPA_GLB)
    for o in baru:
        o.hide_render=False; o.hide_viewport=False
    root=sendi(nama+'_root',None,loc)
    root.rotation_euler=(0,0,rad(yaw)); root.scale=(skala,)*3
    for o in baru:
        if o.parent is None: o.parent=root
    return root

# ---------- karakter ----------
def hijab_khimar(k,nm):
    R=k.R
    def jaring(nama,baris,titik):
        N=64; vs=[]; fs=[]
        for j in range(baris+1):
            for i in range(N):
                x,y,z=titik(j,i/N*2*math.pi); vs.append((x*R,-z*R,y*R))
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
        t=t0+(math.pi-t0)*j/28
        return (RR[0]*math.sin(t)*math.cos(a),RR[1]*math.sin(t)*math.sin(a),RR[2]*math.cos(t))
    jaring(nm+'_hijab',28,tudung)
    KH=[(-0.78,0.62,0.55),(-0.95,0.78,0.68),(-1.12,0.90,0.74),
        (-1.35,0.99,0.77),(-1.60,1.05,0.76),(-1.78,1.08,0.74)]
    jaring(nm+'_khimar',len(KH)-1,
           lambda j,f:(KH[j][1]*math.cos(f),KH[j][0],KH[j][2]*math.sin(f)))
    lathe(nm+'_rok',[(-0.34,0.34,0.30),(-0.12,0.30,0.26),(0.06,0.27,0.23)],
          rok_m,k.pinggul,tutup=False,tebal=0.012)

def dimas(nm,ekspresi='marah'):
    return buat_karakter(dict(nama=nm,kulit=(0.90,0.68,0.50),rambut='jabrik',
        pakaian='kaos',warna_kaos=(0.12,0.12,0.16),celana=(0.18,0.25,0.55),
        ekspresi=ekspresi,tinggi=1.12,gemuk=0.95))
def ibu(nm,ekspresi='menangis'):
    k=buat_karakter(dict(nama=nm,kulit=(0.95,0.76,0.61),rambut='botak',
        pakaian='kaos',warna_kaos=(0.85,0.55,0.15),celana=(0.45,0.25,0.45),
        ekspresi=ekspresi,tinggi=1.0,gemuk=1.08))
    hijab_khimar(k,nm); return k
def ayah(nm,ekspresi='marah'):
    return buat_karakter(dict(nama=nm,kulit=(0.85,0.62,0.45),rambut='pendek',
        warna_rambut=(0.35,0.33,0.32),kumis=True,pakaian='kaos',
        warna_kaos=(0.45,0.50,0.42),celana=(0.30,0.26,0.20),
        ekspresi=ekspresi,tinggi=1.08,gemuk=1.05))
def teman(nm,warna,ekspresi='tertawa',tinggi=1.05):
    return buat_karakter(dict(nama=nm,kulit=(0.88,0.66,0.48),rambut='pendek',
        pakaian='kaos',warna_kaos=warna,celana=(0.20,0.20,0.25),
        ekspresi=ekspresi,tinggi=tinggi,gemuk=0.95))

def taruh(k,x,y,yaw_deg,z=0.0):
    k.root.location=(x,y,z); k.root.rotation_euler=(0,0,rad(yaw_deg))
def pose_nama(k,nama):
    p=pose_berdiri(k); L=k.a_atas+k.a_bawah
    if nama=='tunjuk':
        S=k.bahu[1].location; d=Vector((0.25,-0.92,0.25)).normalized()
        p['lengan'][1]=(S+d*L*0.97,(1,0.5,-0.3),'tunjuk')
        p['lengan'][-1]=((-(k.w+0.14),-0.05,k.torso_h*0.30),(-1.4,0.7,0),'buka')
        p['kepala']=(6,0,-14); p['pinggang']=(9,0,-6)
    elif nama=='angkat2':
        for s in (-1,1):
            S=k.bahu[s].location; d=Vector((s*0.70,-0.25,0.80)).normalized()
            p['lengan'][s]=(S+d*L*0.95,(s,0.3,-0.5),'buka')
        p['kepala']=(-10,0,0); p['pinggang']=(-8,0,0)
    elif nama=='silang':
        for s in (-1,1):
            p['lengan'][s]=((-s*0.16,-k.w-0.16,k.torso_h*0.72),(s,0.6,-0.2),'kepal')
        p['kepala']=(0,0,12); p['pinggang']=(-3,0,0)
    elif nama=='kepala':
        return pose_tangan_ke_kepala(k)
    elif nama=='ulur':  # dua tangan ke depan (peluk / serah uang)
        for s in (-1,1):
            p['lengan'][s]=((s*0.28,-0.48,k.torso_h*0.72),(s,0.5,0.2),'buka')
        p['pinggang']=(8,0,0)
    elif nama=='kerja':  # tangan ke depan bawah (goreng / laci)
        for s in (-1,1):
            p['lengan'][s]=((s*0.24,-0.46,k.torso_h*0.38),(s,0.5,0.3),'buka')
        p['kepala']=(16,0,0); p['pinggang']=(14,0,0)
    elif nama=='satu_depan':
        p['lengan'][1]=((0.26,-0.50,k.torso_h*0.55),(1,0.5,0.2),'kepal')
        p['kepala']=(8,0,-10); p['pinggang']=(10,0,-5)
    terapkan_pose(k,p); return p

def naik_motor(k,motor_loc,yaw=0.0,bungkuk=26):
    """Duduk di jok NMAX: pinggul di atas jok, tangan ke grip, kaki dek."""
    a=rad(yaw)
    # offset lokal motor: root karakter di x=-0.02 (hidung jok), grip x=0.34
    ox,oy=-0.02,0.0
    wx=motor_loc[0]+ox*math.cos(a)-oy*math.sin(a)
    wy=motor_loc[1]+ox*math.sin(a)+oy*math.cos(a)
    taruh(k,wx,wy,yaw+90)  # wajah -Y lokal -> hadap +X motor
    p=pose_berdiri(k)
    p['kaki']={1:(56,66,0),-1:(56,66,0)}
    p['pinggang']=(bungkuk,0,0); p['kepala']=(-bungkuk*0.55,0,0)
    p['duduk_z']=motor_loc[2]+0.90
    for s in (-1,1):
        p['lengan'][s]=((s*0.34,-0.35,k.torso_h*0.34),(s,0.7,0.3),'kepal')
    terapkan_pose(k,p)

# ---------- set jalan kota malam ----------
def set_jalan(cx,malam=True):
    kotak('jalan_aspal',(cx,0,-0.03),(26,7.0,0.06),aspal)
    for i in range(-6,7):
        kotak(f'marka{i}',(cx+i*2.0,0,0.012),(1.1,0.15,0.02),putih)
    for sy in (-3.35,3.35):
        kotak('trotoar',(cx,sy+ (0.55 if sy>0 else -0.55),0.05),(26,1.1,0.16),paving)
        kotak('bibir_trotoar',(cx,sy,0.06),(26,0.22,0.18),beton2)
    # ruko dua sisi fasad menghadap jalan
    warna_ruko=[(0.85,0.60,0.40),(0.55,0.70,0.85),(0.90,0.75,0.45),
                (0.70,0.55,0.80),(0.60,0.80,0.65),(0.88,0.55,0.50)]
    for sisi in (-1,1):
        for i in range(4):
            x=cx-9+i*6.0; h=4.6+ (i%2)*1.3
            mat=bahan(warna_ruko[(i+(0 if sisi>0 else 3))%6],0.85,5,0.35)
            kotak(f'ruko{sisi}_{i}',(x,sisi*7.6,h/2),(5.7,3.6,h),mat,bevel=0.03)
            kotak(f'ruko_atap{sisi}_{i}',(x,sisi*7.6,h+0.15),(6.0,3.9,0.3),beton2)
            for lantai in range(2):
                for j in range(3):
                    kotak(f'jendela{sisi}_{i}_{lantai}_{j}',
                          (x-1.7+j*1.7,sisi*5.78,1.7+lantai*2.0),(1.1,0.06,1.25),
                          jendela_m if malam else dinding2)
            kotak(f'pintu_ruko{sisi}_{i}',(x,sisi*5.78,0.85),(1.3,0.07,1.7),kayu)
            kotak(f'kanopi{sisi}_{i}',(x,sisi*5.35,2.35),(5.2,0.9,0.08),
                  merah if i%2 else biru_m,rot=(rad(sisi*12),0,0))
    teks('teks_toko','TOKO BERKAH',(cx-3,5.72,3.35),0.55,teks_m)
    teks('teks_warung','WARUNG MAKAN',(cx+3,-5.72,3.35),0.55,teks_m,rot=(rad(90),0,rad(180)))
    # tiang lampu kota utuh pangkal-ke-lampu + PointLight praktis
    for i,x in enumerate((cx-7,cx,cx+7)):
        for sisi in (-1,1):
            silinder(f'tiang_lampu{i}_{sisi}',(x,sisi*3.9,2.3),0.07,4.6,baja)
            silinder(f'lengan_lampu{i}_{sisi}',(x,sisi*3.45,4.58),0.045,0.95,baja,
                     rot=(rad(90),0,0))
            bola(f'bola_lampu{i}_{sisi}',(0.17,0.17,0.17),lampu_m,None,(x,sisi*3.0,4.5))
            if malam:
                cahaya(f'cahaya_lampu{i}_{sisi}','POINT',(x,sisi*3.0,4.4),450,(1,0.78,0.45))
    # pohon TreeGen kelapa di trotoar
    for i,(dx,sisi) in enumerate([(-10.5,1),(-4.5,-1),(4.5,1),(10.5,-1)]):
        muat_kelapa(f'kelapa{i}',(cx+dx,sisi*4.35,0.10),0.40,yaw=i*70)
        silinder(f'pot_kelapa{i}',(cx+dx,sisi*4.35,0.28),0.42,0.55,
                 bahan((0.72,0.36,0.22),0.9,10,0.4))
    for i,dx in enumerate((-5.8,-3.9,3.9,5.8)):  # cone pembatas
        lathe(f'cone{i}',[(0,0.20,0.20),(0.06,0.16,0.16),(0.45,0.05,0.05)],
              bahan((0.95,0.45,0.08),0.6,50,0.1),None,(cx+dx,-3.28,0.0))
        lathe(f'cone_putih{i}',[(0.20,0.115,0.115),(0.30,0.09,0.09)],putih,
              None,(cx+dx,-3.28,0.0))

def set_rumah(cx,malam=True):
    kotak('lantai_rumah',(cx,0,-0.03),(11,7.5,0.06),lantai_m)
    kotak('dinding_belakang',(cx,3.2,1.9),(11,0.25,3.8),dinding)
    kotak('dinding_kiri',(cx-5.2,0,1.9),(0.25,6.6,3.8),dinding2)
    kotak('dinding_kanan',(cx+5.2,0,1.9),(0.25,6.6,3.8),dinding2)
    # pintu terbuka + jendela malam
    kotak('kusen_pintu',(cx+3.4,3.05,1.25),(1.25,0.12,2.5),kayu)
    kotak('daun_pintu',(cx+2.55,2.75,1.2),(1.05,0.06,2.4),kayu,rot=(0,0,rad(38)))
    kotak('jendela_rumah',(cx-2.8,3.05,2.1),(1.9,0.08,1.4),
          bahan((0.10,0.16,0.35),0.3,30,0.05,emisi=0.35,ao=False) if malam else dinding2)
    for dx in (-0.62,0,0.62):
        kotak('jeruji',(cx-2.8+dx,2.98,2.1),(0.06,0.05,1.4),baja)
    # jam dinding
    silinder('jam_dinding',(cx+0.6,3.02,2.85),0.34,0.06,putih,rot=(rad(90),0,0))
    kotak('jarum_jam',(cx+0.6,2.97,2.98),(0.035,0.02,0.26),hitam)
    kotak('jarum_menit',(cx+0.72,2.97,2.85),(0.24,0.02,0.035),hitam)
    # meja makan + kursi + piring
    kotak('meja',(cx-0.6,1.5,0.78),(2.2,1.05,0.09),kayu,bevel=0.02)
    for dx in (-0.95,0.95):
        for dy in (-0.4,0.4):
            kotak('kaki_meja',(cx-0.6+dx,1.5+dy,0.37),(0.09,0.09,0.74),coklat)
    for i,dx in enumerate((-1.5,0.3)):
        kotak(f'kursi_duduk{i}',(cx+dx,0.62,0.46),(0.5,0.48,0.07),biru_m,bevel=0.02)
        kotak(f'kursi_sandar{i}',(cx+dx,0.40,0.82),(0.5,0.06,0.72),biru_m,bevel=0.02)
        for lx in (-0.2,0.2):
            for ly in (-0.18,0.18):
                kotak(f'kursi_kaki{i}',(cx+dx+lx,0.62+ly,0.22),(0.055,0.055,0.44),biru_m)
    for i,dx in enumerate((-1.25,-0.55,0.1)):
        silinder(f'piring{i}',(cx+dx,1.45,0.85),0.17,0.035,putih)
        bola(f'nasi{i}',(0.12,0.12,0.055),putih,None,(cx+dx,1.45,0.90))
    # lemari laci uang + foto keluarga + kalender
    kotak('lemari_laci',(cx-3.9,2.55,0.75),(1.5,0.65,1.5),kayu,bevel=0.02)
    for i in range(3):
        kotak(f'laci{i}',(cx-3.9,2.20,0.38+i*0.48),(1.3,0.05,0.38),coklat)
        bola(f'knop_laci{i}',(0.045,)*3,baja,None,(cx-3.9,2.16,0.38+i*0.48))
    kotak('laci_terbuka',(cx-3.9,1.95,1.34),(1.3,0.55,0.10),coklat)
    kotak('foto_keluarga',(cx-1.2,3.02,2.75),(1.15,0.06,0.85),kayu)
    kotak('foto_isi',(cx-1.2,2.98,2.75),(1.0,0.04,0.70),
          bahan((0.65,0.80,0.92),0.7,40,0.05))
    kotak('kalender',(cx+1.9,3.02,2.6),(0.62,0.05,0.85),putih)
    kotak('kalender_merah',(cx+1.9,2.98,2.92),(0.62,0.04,0.22),merah)
    # lampu gantung praktis
    silinder('kabel_lampu',(cx,0.6,3.55),0.02,0.7,hitam)
    bola('bola_lampu_rumah',(0.16,0.16,0.16),lampu_m,None,(cx,0.6,3.15))
    cahaya('cahaya_rumah','POINT',(cx,0.4,3.0),220,(1,0.80,0.52))
    cahaya('fill_rumah','POINT',(cx,-4.5,2.6),140,(0.85,0.90,1.0))

def gerobak_gorengan(cx,x,y,yaw=0):
    root=sendi('gerobak_root',None,(cx+x,y,0)); root.rotation_euler=(0,0,rad(yaw))
    kotak('gerobak_badan',(0,0,0.95),(2.0,0.85,0.95),kayu,parent=root,bevel=0.03)
    kotak('gerobak_etalase',(0,-0.18,1.72),(1.85,0.55,0.62),
          bahan((0.75,0.88,0.95),0.08,30,0.02),parent=root)
    for dx in (-0.92,0.92):
        kotak('gerobak_tiang',(dx,0.30,1.85),(0.07,0.07,1.9),coklat,parent=root)
    kotak('gerobak_atap',(0,0,2.85),(2.25,1.15,0.08),merah,parent=root,
          rot=(rad(7),0,0),bevel=0.02)
    kotak('spanduk_gorengan',(0,-0.47,2.35),(1.9,0.04,0.42),spanduk_m,parent=root)
    teks('teks_gorengan','GORENGAN BU SARI',(0,-0.50,2.35),0.24,teks_m,parent=root)
    for dx in (-0.72,0.72):
        silinder('roda_gerobak',(dx,0.30,0.34),0.34,0.07,hitam,
                 rot=(0,rad(90),0),parent=root)
        silinder('pelek_gerobak',(dx,0.30,0.34),0.16,0.085,baja,
                 rot=(0,rad(90),0),parent=root)
    # wajan + gorengan + nampan
    silinder('wajan',(0.55,0.28,1.50),0.34,0.10,hitam,parent=root)
    silinder('minyak',(0.55,0.28,1.55),0.30,0.03,
             bahan((0.95,0.70,0.15),0.15,40,0.02),parent=root)
    random.seed(7)
    for i in range(14):
        bola(f'gorengan{i}',(0.075,0.06,0.045),gorengan_m,root,
             (-0.72+(i%5)*0.19,-0.20+(i//5)*0.16,1.48))
    for i in range(5):
        bola(f'gorengan_wajan{i}',(0.07,0.055,0.04),gorengan_m,root,
             (0.42+(i%3)*0.16,0.20+(i//3)*0.16,1.59))
    return root

def set_rs(cx):
    kotak('lantai_rs',(cx,0,-0.03),(11,7.5,0.06),
          bahan((0.88,0.92,0.94),0.5,8,0.25))
    kotak('dinding_rs',(cx,3.2,1.9),(11,0.25,3.8),
          bahan((0.82,0.92,0.90),0.85,6,0.3))
    kotak('dinding_rs_kiri',(cx-5.2,0,1.9),(0.25,6.6,3.8),dinding2)
    kotak('dinding_rs_kanan',(cx+5.2,0,1.9),(0.25,6.6,3.8),dinding2)
    kotak('jendela_rs',(cx-2.9,3.05,2.2),(2.1,0.08,1.5),
          bahan((0.55,0.75,0.95),0.25,30,0.05,emisi=0.5,ao=False))
    kotak('papan_rs',(cx+1.8,3.02,2.9),(2.4,0.06,0.55),putih)
    teks('teks_rs','RUANG PERAWATAN',(cx+1.8,2.97,2.9),0.30,
         bahan((0.10,0.45,0.40),0.6,60,0.05))
    # ranjang: rangka, kasur, bantal, selimut, sandaran kepala naik
    kotak('ranjang_rangka',(cx-0.4,1.15,0.55),(1.15,2.7,0.16),baja,bevel=0.02)
    kotak('kasur',(cx-0.4,1.15,0.72),(1.05,2.6,0.20),putih,bevel=0.05)
    kotak('kasur_kepala',(cx-0.4,2.18,0.95),(1.05,0.85,0.18),putih,
          rot=(rad(-32),0,0),bevel=0.05)
    kotak('bantal',(cx-0.4,2.30,1.08),(0.72,0.45,0.16),putih,
          rot=(rad(-32),0,0),bevel=0.06)
    kotak('selimut',(cx-0.4,0.55,0.84),(1.08,1.55,0.10),
          bahan((0.35,0.65,0.85),0.9,85,0.25),bevel=0.04)
    for dx in (-0.5,0.5):
        for dy in (-1.2,1.2):
            silinder('kaki_ranjang',(cx-0.4+dx,1.15+dy,0.26),0.045,0.52,baja)
            bola('roda_ranjang',(0.09,0.09,0.09),hitam,None,(cx-0.4+dx,1.15+dy,0.09))
    # tiang infus + kantong + selang
    silinder('tiang_infus',(cx+0.75,2.15,1.05),0.03,2.1,baja)
    kotak('kantong_infus',(cx+0.75,2.15,1.92),(0.24,0.07,0.36),
          bahan((0.85,0.95,1.0),0.25,30,0.02),bevel=0.04)
    garis('selang_infus',[(cx+0.75,2.15,1.72),(cx+0.55,1.95,1.35),
                          (cx+0.15,1.75,1.12)],0.012,putih)
    # monitor jantung
    kotak('monitor',(cx+1.65,2.45,1.55),(0.85,0.10,0.62),hitam,bevel=0.02)
    kotak('layar_monitor',(cx+1.65,2.39,1.55),(0.74,0.04,0.50),
          bahan((0.05,0.25,0.15),0.4,40,0.02,emisi=0.8,ao=False))
    garis('garis_jantung',[(cx+1.35,2.36,1.55),(cx+1.50,2.36,1.55),
          (cx+1.58,2.36,1.72),(cx+1.66,2.36,1.42),(cx+1.74,2.36,1.55),
          (cx+1.95,2.36,1.55)],0.014,
          bahan((0.2,1.0,0.45),0.5,40,0.0,emisi=1.6,ao=False))
    silinder('tiang_monitor',(cx+1.65,2.45,0.65),0.04,1.25,baja)
    # kursi tunggu
    for i,dx in enumerate((2.6,3.5)):
        kotak(f'kursi_rs{i}',(cx+dx,2.45,0.47),(0.62,0.55,0.08),biru_m,bevel=0.02)
        kotak(f'kursi_rs_sandar{i}',(cx+dx,2.72,0.88),(0.62,0.07,0.75),biru_m,bevel=0.02)
        for lx in (-0.25,0.25):
            silinder(f'kursi_rs_kaki{i}',(cx+dx+lx,2.45,0.22),0.03,0.44,baja)
    kotak('meja_rs',(cx-2.2,2.35,0.62),(0.9,0.6,0.08),putih,bevel=0.02)
    silinder('gelas_rs',(cx-2.2,2.35,0.76),0.07,0.16,
             bahan((0.80,0.92,1.0),0.15,30,0.02))
    cahaya('cahaya_rs','POINT',(cx,0.2,3.3),320,(0.95,0.98,1.0))
    cahaya('fill_rs','POINT',(cx,-4.5,2.6),180,(0.90,0.95,1.0))
    kotak('lampu_plafon',(cx,0.6,3.72),(2.6,0.7,0.07),lampu_m)

def mobil(cx,x,y,yaw=0):
    root=sendi('mobil_root',None,(cx+x,y,0)); root.rotation_euler=(0,0,rad(yaw))
    cat=bahan((0.75,0.78,0.82),0.22,40,0.05)
    kotak('mobil_badan',(0,0,0.62),(4.3,1.78,0.72),cat,parent=root,bevel=0.14)
    kotak('mobil_kabin',(-0.15,0,1.18),(2.3,1.62,0.62),
          bahan((0.12,0.20,0.30),0.12,30,0.02),parent=root,bevel=0.16)
    kotak('mobil_atap',(-0.15,0,1.52),(2.15,1.55,0.09),cat,parent=root,bevel=0.04)
    for dx in (-1.45,1.45):
        for dy in (-0.82,0.82):
            silinder('ban_mobil',(dx,dy,0.36),0.36,0.24,hitam,
                     rot=(rad(90),0,0),parent=root)
            silinder('pelek_mobil',(dx,dy*1.01,0.36),0.19,0.25,baja,
                     rot=(rad(90),0,0),parent=root)
            bola('bayang_mobil',(0.42,0.18,0.012),
                 bahan((0.04,0.04,0.04),1.0,20,0.0,ao=False),root,(dx,dy,0.012))
    for dy in (-0.58,0.58):
        bola('lampu_mobil',(0.10,0.20,0.13),lampu_m,root,(2.16,dy,0.72))
    cahaya('sorot_mobil','SPOT',(cx+x+2.2,y,0.75),900,(1,0.9,0.7),
           rot=(rad(88),0,rad(-90+yaw)),sudut=42)
    return root

# ---------- kamera + dunia ----------
sc=bpy.context.scene
cam_data=bpy.data.cameras.new('kamera'); cam_data.lens=42
cam_data.sensor_fit='HORIZONTAL'
cam=pasang(bpy.data.objects.new('kamera',cam_data),loc=(0,-9,2))
sc.camera=cam
def kamera(pos,target,lens=42):
    cam.location=pos; cam_data.lens=lens
    cam.rotation_euler=(Vector(target)-Vector(pos)).to_track_quat('-Z','Y').to_euler()
def latar(warna,kuat):
    w=sc.world or bpy.data.worlds.new('dunia'); sc.world=w; w.use_nodes=True
    bg=next(n for n in w.node_tree.nodes if n.type=='BACKGROUND')
    bg.inputs['Color'].default_value=srgb(warna); bg.inputs['Strength'].default_value=kuat

shots=[]  # (nama, objek, karakter_root, duduk, kamera_fn, latar)
def mulai():
    return set(bpy.data.objects)
def selesai(nama,awal,chars,duduk,kam,target,lens,bg):
    objs=[o for o in bpy.data.objects if o not in awal]
    pos=kam()
    sembunyi={o for o in objs if o.hide_render}
    shots.append((nama,objs,[c.root.name for c in chars],set(duduk),
                  lambda pos=pos,target=target,lens=lens:(pos,target,lens),bg,sembunyi))

MERAH=(0.75,0.02,0.05); BIRU=(0.02,0.18,0.85); HIJAU=(0.0,0.55,0.30)

# ===== SHOT 1: HOOK balapan liar malam =====
awal=mulai(); cx=0
set_jalan(cx,malam=True)
# spanduk START melintang jalan
for sy in (-3.2,3.2):
    silinder('tiang_start',(cx-3.6,sy,1.7),0.05,3.4,baja)
kotak('spanduk_start',(cx-3.6,0,3.15),(0.05,6.4,0.62),spanduk_m)
teks('teks_start','START',(cx-3.68,0,3.15),0.5,teks_m,rot=(rad(90),0,rad(-90)))
m1=muat_nmax('nmax_dimas',(cx-0.4,-1.05,0),MERAH,yaw=4)
m2=muat_nmax('nmax_lawan',(cx-0.55,1.15,0),BIRU,yaw=-3)
d1=dimas('dimas1','marah'); naik_motor(d1,(cx-0.4,-1.05,0),yaw=4,bungkuk=34)
l1=teman('lawan1',(0.15,0.35,0.85),'marah'); naik_motor(l1,(cx-0.55,1.15,0),yaw=-3,bungkuk=34)
chars=[d1,l1]
# penonton pinggir jalan berimprovisasi, jarak >=1,1 m anti-tembus
penonton=[((0.95,0.75,0.10),'tertawa'),((0.20,0.75,0.35),'kaget'),
          ((0.90,0.40,0.15),'tertawa'),((0.55,0.30,0.85),'senyum'),
          ((0.95,0.95,0.95),'tertawa'),((0.15,0.65,0.75),'kaget')]
for i,(w,e) in enumerate(penonton):
    k=teman(f'penonton{i}',w,e,tinggi=0.98+(i%3)*0.06)
    sisi=-1 if i<3 else 1
    px=cx-5.6+(i%3)*5.6 if sisi<0 else cx-2.4+(i%3)*2.4
    taruh(k,px,2.95,0)  # semua penonton sisi jauh, kamera bebas
    pose_nama(k,'angkat2' if i%2==0 else 'tunjuk')
    chars.append(k)
# starter angkat bendera di tengah pinggir
st=teman('starter',(0.95,0.95,0.95),'kaget')
taruh(st,cx-3.6,2.15,0); pose_nama(st,'angkat2')
kotak('bendera_start',(cx-3.25,2.15,2.55),(0.65,0.03,0.42),
      bahan((0.1,0.1,0.1),0.8,60,0.1))
chars.append(st)
cahaya('sorot_dimas','SPOT',(cx+0.45,-1.05,0.85) ,900,(1,0.92,0.75),
       rot=(rad(88),0,rad(-86)),sudut=40)
cahaya('sorot_lawan','SPOT',(cx+0.3,1.15,0.85) ,900,(1,0.92,0.75),
       rot=(rad(88),0,rad(-93)),sudut=40)
cahaya('rim_malam','POINT',(cx-4.5,0,3.6),500,(0.55,0.70,1.0))
selesai('01-hook-balapan',awal,chars,{'dimas1_root','lawan1_root'},
        lambda:(cx+3.6,-3.9,1.45),(cx-0.9,0.25,0.85),44,((0.03,0.05,0.14),0.55))

# ===== SHOT 2: melawan orang tua di rumah =====
awal=mulai(); cx=30
set_rumah(cx,malam=True)
d2=dimas('dimas2','marah'); taruh(d2,cx+0.9,-0.5,215); pose_nama(d2,'tunjuk')
i2=ibu('ibu2','menangis'); taruh(i2,cx-0.7,0.55,35); pose_nama(i2,'kepala')
a2=ayah('ayah2','marah'); taruh(a2,cx+2.35,1.15,245); pose_nama(a2,'tunjuk')
selesai('02-melawan-orang-tua',awal,[d2,i2,a2],set(),
        lambda:(cx+0.4,-6.2,2.0),(cx+0.6,0.4,1.05),42,((0.05,0.06,0.12),0.4))

# ===== SHOT 3: curi uang laci, ibu menangis =====
awal=mulai(); cx=60
set_rumah(cx,malam=True)
d3=dimas('dimas3','marah'); taruh(d3,cx-3.55,1.25,0); pose_nama(d3,'kerja')
# uang di tangan Dimas
for i in range(3):
    kotak(f'uang_curi{i}',(cx-3.30,1.72,1.06+i*0.012),(0.30,0.15,0.008),uang_m,
          rot=(rad(-18),0,rad(i*14-14)))
i3=ibu('ibu3','menangis'); taruh(i3,cx-1.05,-0.35,300); pose_nama(i3,'kepala')
a3=ayah('ayah3','menangis'); taruh(a3,cx+1.55,0.9,235); pose_nama(a3,'ulur')
selesai('03-curi-uang-ibu',awal,[d3,i3,a3],set(),
        lambda:(cx-0.9,-5.8,1.95),(cx-1.7,1.0,1.0),44,((0.05,0.06,0.12),0.4))

# ===== SHOT 4: tantangan taruhan malam =====
awal=mulai(); cx=90
set_jalan(cx,malam=True)
m4=muat_nmax('nmax_dimas4',(cx-0.3,-0.7,0),MERAH,yaw=0)
d4=dimas('dimas4','marah'); naik_motor(d4,(cx-0.3,-0.7,0),yaw=0,bungkuk=18)
t4=teman('teman4',(0.95,0.60,0.10),'kaget')
taruh(t4,cx+1.55,0.75,235); pose_nama(t4,'ulur')
for i in range(4):  # uang taruhan di tangan teman
    kotak(f'uang_taruhan{i}',(cx+1.18,0.42,1.12+i*0.014),(0.32,0.16,0.008),uang_m,
          rot=(rad(-25),0,rad(35+i*10)))
t4b=teman('teman4b',(0.30,0.30,0.85),'tertawa')
taruh(t4b,cx-2.3,1.55,205); pose_nama(t4b,'angkat2')
cahaya('sorot_dimas4','SPOT',(cx+0.55,-0.7,0.85) ,900,(1,0.92,0.75),
       rot=(rad(88),0,rad(-90)),sudut=40)
selesai('04-tantangan-taruhan',awal,[d4,t4,t4b],{'dimas4_root'},
        lambda:(cx+3.2,-3.9,1.5),(cx+0.1,0.0,0.95),44,((0.03,0.05,0.14),0.55))

# ===== SHOT 5: kecelakaan =====
awal=mulai(); cx=120
set_jalan(cx,malam=True)
m5=muat_nmax('nmax_jatuh',(cx-0.2,-0.9,0.30),MERAH,yaw=28,roll=72)
d5=dimas('dimas5','kaget')
d5.root.location=(cx+1.15,0.55,0.30)
d5.root.rotation_euler=(rad(-88),0,rad(115))  # terbaring telentang di aspal
p=pose_berdiri(d5)
for s in (-1,1):
    p['lengan'][s]=((s*0.62,-0.15,k_torso:=d5.torso_h*0.85),(s,0.4,0),'buka')
p['kaki']={1:(18,32,0),-1:(-8,14,0)}
terapkan_pose(d5,p)
# helm terlepas menggelinding di aspal
bola('helm_lepas',(0.30,0.30,0.27),kuning,None,(cx+2.15,-0.55,0.27))
kotak('kaca_helm',(cx+2.15,-0.83,0.30),(0.42,0.05,0.20),
      bahan((0.15,0.20,0.28),0.15,30,0.02))
mobil(cx,3.4,1.85,yaw=180)
t5=teman('teman5',(0.20,0.75,0.35),'kaget')
taruh(t5,cx-2.5,1.7,215); pose_nama(t5,'kepala')
t5b=teman('teman5b',(0.90,0.40,0.15),'kaget')
taruh(t5b,cx+0.4,2.85,180); pose_nama(t5b,'ulur')
cahaya('rim_kecelakaan','POINT',(cx-3.5,-2.5,3.4),550,(0.55,0.70,1.0))
selesai('05-kecelakaan',awal,[d5,t5,t5b],{'dimas5_root'},
        lambda:(cx+3.6,-5.2,2.1),(cx+0.4,0.2,0.55),40,((0.03,0.05,0.14),0.55))

# ===== SHOT 6: rumah sakit, penyesalan =====
awal=mulai(); cx=150
set_rs(cx)
d6=dimas('dimas6','menangis')
taruh(d6,cx-0.4,1.55,0)
p=pose_berdiri(d6)
p['kaki']={1:(84,6,0),-1:(84,6,0)}; p['duduk_z']=1.02
p['pinggang']=(24,0,0); p['kepala']=(14,0,-16)
p['lengan'][1]=((0.42,-0.30,d6.torso_h*0.45),(1,0.6,0.2),'buka')
p['lengan'][-1]=((-0.30,-0.34,d6.torso_h*0.55),(-1,0.6,0.2),'buka')
terapkan_pose(d6,p)
# gips kaki kiri memanjang ke ujung ranjang
silinder('gips_kaki',(cx-0.62,0.55,0.98),0.145,0.85,putih,rot=(rad(90),0,0))
i6=ibu('ibu6','menangis'); taruh(i6,cx+0.85,1.35,270); pose_nama(i6,'ulur')
a6=ayah('ayah6','menangis'); taruh(a6,cx-1.85,1.75,110); pose_nama(a6,'ulur')
selesai('06-rumah-sakit',awal,[d6,i6,a6],{'dimas6_root'},
        lambda:(cx+0.7,-5.4,2.05),(cx-0.3,1.3,1.05),42,((0.75,0.85,0.95),0.5))

# ===== SHOT 7: ayah tertidur di kursi RS =====
awal=mulai(); cx=180
set_rs(cx)
d7=dimas('dimas7','menangis')
taruh(d7,cx-0.4,1.55,0)
p=pose_berdiri(d7)
p['kaki']={1:(84,6,0),-1:(84,6,0)}; p['duduk_z']=1.02
p['pinggang']=(18,0,14); p['kepala']=(10,0,38)
terapkan_pose(d7,p)
silinder('gips_kaki7',(cx-0.62,0.55,0.98),0.145,0.85,putih,rot=(rad(90),0,0))
a7=ayah('ayah7','senyum')
taruh(a7,cx+2.6,2.02,180)
p=pose_berdiri(a7)
p['kaki']={1:(82,88,0),-1:(82,88,0)}; p['duduk_z']=0.62
p['pinggang']=(16,0,0); p['kepala']=(18,10,0)
for s in (-1,1):
    p['lengan'][s]=((s*0.20,-0.34,a7.torso_h*0.28),(s,0.6,0.3),'buka')
terapkan_pose(a7,p)
# kantong makanan sederhana di samping kursi ayah
kotak('kantong_makanan',(cx+3.25,2.15,0.20),(0.36,0.30,0.40),
      bahan((0.92,0.90,0.85),0.9,70,0.15),bevel=0.05)
selesai('07-ayah-tertidur-rs',awal,[d7,a7],{'dimas7_root','ayah7_root'},
        lambda:(cx+1.1,-5.6,2.1),(cx+0.9,1.7,1.0),42,((0.75,0.85,0.95),0.5))

# ===== SHOT 8: bantu ibu jualan gorengan pagi =====
awal=mulai(); cx=210
kotak('jalan_pagi',(cx,-3.4,-0.03),(24,4.6,0.06),aspal)
for i in range(-5,6):
    kotak(f'marka_pagi{i}',(cx+i*2.0,-3.4,0.012),(1.1,0.15,0.02),putih)
kotak('trotoar_pagi',(cx,0.6,0.04),(24,3.6,0.14),paving)
kotak('rumah_pagi',(cx-3.5,4.6,2.2),(8.5,3.2,4.4),dinding,bevel=0.03)
kotak('atap_rumah_pagi',(cx-3.5,4.6,4.62),(9.1,3.8,0.28),
      bahan((0.65,0.30,0.20),0.85,8,0.35))
kotak('pintu_pagi',(cx-5.2,2.95,1.15),(1.15,0.08,2.3),kayu)
kotak('jendela_pagi',(cx-2.2,2.95,2.3),(1.7,0.08,1.3),dinding2)
muat_kelapa('kelapa_pagi',(cx+4.6,2.6,0.10),0.44,yaw=40)
gerobak_gorengan(cx,-0.4,1.15,yaw=0)
i8=ibu('ibu8','senyum'); taruh(i8,cx-1.95,0.55,270,0.11); pose_nama(i8,'kerja')
d8=dimas('dimas8','senyum'); taruh(d8,cx+1.35,0.55,90,0.11); pose_nama(d8,'kerja')
# tongkat bantu Dimas bersandar gerobak
silinder('tongkat_dimas',(cx+1.75,0.62,0.62),0.028,1.25,baja,rot=(rad(14),0,rad(8)))
p8=teman('pembeli8',(0.20,0.65,0.75),'senyum')
taruh(p8,cx-2.15,-1.55,35,0.11); pose_nama(p8,'ulur')
cahaya('matahari_pagi','SUN',(cx-6,-6,9),3.2,(1,0.92,0.78),rot=(rad(48),rad(-30),0))
cahaya('fill_pagi','POINT',(cx,-5.5,3.2),160,(0.85,0.90,1.0))
selesai('08-bantu-jualan-gorengan',awal,[i8,d8,p8],set(),
        lambda:(cx+0.2,-7.0,2.3),(cx-0.3,0.7,1.25),42,((0.55,0.75,0.95),0.75))

# ===== SHOT 9: peluk ayah, penutup =====
awal=mulai(); cx=240
kotak('halaman',(cx,0,-0.03),(20,9,0.06),paving)
kotak('rumah_teras',(cx,4.4,2.2),(10,3.0,4.4),dinding,bevel=0.03)
kotak('atap_teras',(cx,4.4,4.62),(10.6,3.6,0.28),bahan((0.65,0.30,0.20),0.85,8,0.35))
kotak('pintu_teras',(cx+1.8,2.85,1.15),(1.2,0.08,2.3),kayu)
kotak('jendela_teras',(cx-2.4,2.85,2.3),(1.8,0.08,1.3),dinding2)
for dx in (-3.6,-1.2,1.2,3.6):
    silinder('tiang_teras',(cx+dx,1.55,1.45),0.09,2.9,kayu)
kotak('kanopi_teras',(cx,2.15,2.98),(8.6,1.9,0.10),merah,rot=(rad(10),0,0))
muat_kelapa('kelapa_teras',(cx-5.2,1.2,0.05),0.42,yaw=120)
muat_kelapa('kelapa_teras2',(cx+5.4,0.6,0.05),0.38,yaw=250)
# pagar yang diperbaiki + papan
for i in range(7):
    kotak(f'pagar{i}',(cx-3.6+i*0.55,-2.2,0.55),(0.14,0.06,1.1),kayu)
kotak('pagar_rel',(cx-1.95,-2.2,0.78),(3.6,0.05,0.14),coklat)
d9=dimas('dimas9','menangis'); taruh(d9,cx-0.38,0.35,270); pose_nama(d9,'ulur')
a9=ayah('ayah9','senyum'); taruh(a9,cx+0.50,0.35,90); pose_nama(a9,'ulur')
i9=ibu('ibu9','senyum'); taruh(i9,cx+1.95,-0.55,225); pose_nama(i9,'ulur')
cahaya('matahari_sore','SUN',(cx-6,-6,8),3.0,(1,0.88,0.70),rot=(rad(52),rad(-28),0))
cahaya('fill_sore','POINT',(cx,-5.5,3.0),150,(0.90,0.90,1.0))
selesai('09-peluk-ayah',awal,[d9,a9,i9],set(),
        lambda:(cx+0.3,-6.6,2.15),(cx+0.5,0.4,1.15),42,((0.60,0.78,0.95),0.75))


# ---------- VIDEO 1: balapan, kamera keliling ----------
def buat_video():
    nama,objs,chars,duduk,kam,bg,sembunyi=shots[0]
    for _,o2,_,_,_,_,_ in shots:
        for o in o2:
            o.hide_render=(o not in objs) or (o in sembunyi)
            o.hide_viewport=o.hide_render
    latar(*bg)
    for o in objs:  # kelapa TreeGen berat, di luar framing kamera video
        if o.name.startswith('kelapa'):
            o.hide_render=True; o.hide_viewport=True
    # garis kecepatan (speed lines) mengelilingi kedua motor
    garis_m=bahan((0.9,0.95,1.0),0.4,40,0.0,emisi=1.1,ao=False)
    random.seed(11)
    for mi,motor in enumerate((m1,m2)):
        for i in range(10):
            y=random.choice((-1,1))*random.uniform(0.55,1.15)
            z=random.uniform(0.25,1.55); x=random.uniform(-1.6,1.2)
            ln=random.uniform(0.45,0.95)
            kotak(f'garis_kecepatan{mi}_{i}',(x,y,z),(ln,0.008,0.008),garis_m,parent=motor)
    # posisi awal
    awal_m1=m1.location.copy(); awal_m2=m2.location.copy()
    awal_d1=d1.root.location.copy(); awal_l1=l1.root.location.copy()
    spot1=bpy.data.objects['sorot_dimas']; spot2=bpy.data.objects['sorot_lawan']
    awal_s1=spot1.location.copy(); awal_s2=spot2.location.copy()
    roda=[]
    for motor in (m1,m2):
        for o in motor.children_recursive:
            if o.name.startswith(('Roda_Depan','Roda_Belakang')):
                roda.append(o)
    NF=120
    def jarak(t):  # akselerasi: -5,5 -> +8,5 m relatif posisi awal
        return -5.5+14.0*(t**1.35)
    def kamera_untuk(f,mx):
        # mx = x motor Dimas; fase kamera keliling
        if f<=30:    # sorot bodi samping
            t=f/30; pos=(mx-0.3,-5.3+0.6*t,1.15); tgt=(mx,-0.9,0.75); lens=42
        elif f<=60:  # pindah depan 3/4
            t=(f-30)/30; pos=(mx+1.2+2.6*t,-3.6+0.9*t,1.15+0.25*t); tgt=(mx+0.3,-0.8,0.8); lens=44
        elif f<=90: # belakang 3/4
            t=(f-60)/30; pos=(mx+3.8-7.4*t,-2.7+0.4*t,1.4+0.3*t); tgt=(mx-0.2,-0.6,0.85); lens=44
        elif f<=110: # wajah karakter dekat
            t=(f-90)/20; pos=(mx-3.6+5.2*t,-3.5+1.0*t,1.7-0.1*t); tgt=(mx-0.05,-1.05,1.5); lens=52
        else:        # ikuti balapan, tarik mundur
            t=(f-110)/10; pos=(mx+1.6+2.4*t,-2.5-1.7*t,1.6+0.9*t); tgt=(mx+0.4,0.1,0.8); lens=40
        return pos,tgt,lens
    for f in range(1,NF+1,4):
        t=(f-1)/(NF-1); dx=jarak(t)
        dx2=dx-0.55*math.sin(t*math.pi*1.6)  # lawan salip-menyalip
        for ob,awal,d in ((m1,awal_m1,dx),(d1.root,awal_d1,dx),
                          (spot1,awal_s1,dx),(m2,awal_m2,dx2),
                          (l1.root,awal_l1,dx2),(spot2,awal_s2,dx2)):
            ob.location=(awal.x+d,awal.y,awal.z+(0.012*math.sin(f*0.9) if ob in (d1.root,l1.root) else 0))
            ob.keyframe_insert('location',frame=f)
        for r in roda:
            r.rotation_euler=(0,-dx/0.27,0)
            r.keyframe_insert('rotation_euler',frame=f)
        pos,tgt,lens=kamera_untuk(f,awal_m1.x+dx)
        kamera(pos,tgt,lens)
        cam.keyframe_insert('location',frame=f)
        cam.keyframe_insert('rotation_euler',frame=f)
        cam_data.keyframe_insert('lens',frame=f)
    sc.frame_start=int(os.environ.get('FRAME_START','1'))
    sc.frame_end=int(os.environ.get('FRAME_END',str(NF))); sc.render.fps=24
    sc.cycles.max_bounces=4; sc.cycles.use_adaptive_sampling=True
    sc.cycles.adaptive_threshold=0.05; sc.render.use_persistent_data=True
    sc.render.use_motion_blur=True
    sc.render.motion_blur_shutter=0.5
    vdir=os.path.join(OUT,'video-frames'); os.makedirs(vdir,exist_ok=True)
    sc.render.filepath=os.path.join(vdir,'frame-')
    if audit and not os.environ.get('NO_AUDIT'):
        sc.frame_set(72); bpy.context.view_layer.update()
        temuan=audit.audit_shot(karakter=chars,kamera=cam,duduk=duduk,
                                csv_path=os.path.join(OUT,'audit-video1.csv'),
                                label='video1')
        print(f'AUDIT video1: {len(temuan)} temuan')
    bpy.ops.render.render(animation=True)
    print('VIDEO_SELESAI',NF)

# ---------- render + audit anti-tembus ----------
sc.render.engine=os.environ.get('ENGINE','CYCLES')
sc.cycles.samples=int(os.environ.get('SAMPLES','24'))
sc.cycles.use_denoising=True
sc.cycles.device='CPU'
sc.render.resolution_x=720; sc.render.resolution_y=1280
sc.render.resolution_percentage=int(os.environ.get('RES_PCT','100'))
sc.render.image_settings.file_format='PNG'
sc.view_settings.view_transform='Standard'  # palette Standard paten
bloom(sc) if not os.environ.get('NO_BLOOM') else None
if os.environ.get('VIDEO'):
    buat_video(); raise SystemExit
only=os.environ.get('ONLY','')
for nama,objs,chars,duduk,kam,bg,sembunyi in shots:
    if only and only not in nama: continue
    for _,o2,_,_,_,_,_ in shots:
        for o in o2:
            o.hide_render = (o not in objs) or (o in sembunyi)
            o.hide_viewport = o.hide_render
    pos,target,lens=kam(); kamera(pos,target,lens)
    print('KAMERA',nama,pos,target,lens,cam_data.sensor_width,cam_data.sensor_height,cam_data.sensor_fit,sc.camera.name)
    latar(*bg)
    bpy.context.view_layer.update()
    if audit:
        temuan=audit.audit_shot(karakter=chars,kamera=cam,duduk=duduk,
                                csv_path=os.path.join(OUT,f'audit-{nama}.csv'),
                                label=nama)
        print(f'AUDIT {nama}: {len(temuan)} temuan')
        for t in temuan[:12]: print('  TEMBUS',t)
    sc.render.filepath=os.path.join(OUT,nama+'.png')
    bpy.ops.render.render(write_still=True)
    print('DONE',nama)
print('SELESAI SEMUA STILL')
