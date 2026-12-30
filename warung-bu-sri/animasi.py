# animasi.py — animasi render penuh Warung Bu Sri (22 shot, 34 baris, 24 fps)
# Basis: buat_stills.py (dunia+SHOTS, di-exec sampai loop still).
# Timeline: timeline.json (agen VO) 34 baris; tiap shot menutup rentang
# baris di SHOTS[i]['baris']. Kamera/pose berganti per shot (hard cut),
# mulut pembicara berganti per baris. Tanpa timeline.json: dummy
# 3,5 dtk/baris (tes saja; final wajib timeline asli).
# Pakai: blender -b --python animasi.py -- anim START END OUTDIR SAMPLES
#        blender -b --python animasi.py -- audit | info
# Gerak: pose-to-pose 0,45 dtk (anticipation->overshoot->settle),
# pendengar diam, kedip tidak serempak (udin 41/83, busri 97/97),
# dialog berhadapan (badan+toleh kepala ke lawan, total maks 65 deg),
# pendukung beraksi sendiri tiap shot, pejalan berjalan translasi,
# ayam patuk/berkokok + langkah kecil, uap naik, mobil lewat +X roda
# berputar sudut=jarak/r.
import bpy, json, math, os, sys, time
from mathutils import Vector, Matrix

FPS=24
BASE_ANIM=os.path.dirname(os.path.abspath(__file__)) if '__file__' in globals() else os.getcwd()
argv=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
MODE=argv[0] if argv else 'info'

_src=open(os.path.join(BASE_ANIM,'buat_stills.py')).read()
_marker="outdir=os.path.join(BASE,'stills')"
assert _marker in _src
exec(compile(_src.split(_marker)[0],'buat_stills(dunia)','exec'),globals())
sc.render.fps=FPS
sc.render.resolution_x,sc.render.resolution_y=720,1280
sc.render.resolution_percentage=100
sc.render.image_settings.file_format='PNG'

N_BARIS=34
PEMBICARA_BAKU=['udin','busri']*17
def _norm(v):
    if not v: return None
    s=str(v).strip().lower()
    if 'semua' in s: return 'semua'
    if 'sri' in s or 'busri' in s or 'bu ' in s: return 'busri'
    if 'udin' in s: return 'udin'
    return None
def _ambil(d,kunci):
    for k in kunci:
        if isinstance(d,dict) and d.get(k) is not None: return d[k]
    return None

def baca_timeline():
    path=os.path.join(BASE_ANIM,'timeline.json')
    if not os.path.exists(path): return None,'timeline.json belum ada'
    try: data=json.load(open(path))
    except Exception as e: return None,f'timeline.json tidak terbaca: {e}'
    baris=None
    if isinstance(data,list): baris=data
    elif isinstance(data,dict):
        for k in ('lines','baris','timeline','shots','segmen','segments'):
            if isinstance(data.get(k),list): baris=data[k]; break
    if not baris: return None,'daftar baris tidak ditemukan'
    def nomor(b):
        n=_ambil(b,('i','index','no','nomor','id'))
        return int(n) if isinstance(n,(int,float)) else 999
    if all(nomor(b)!=999 for b in baris): baris=sorted(baris,key=nomor)
    segs,t=[],0.0
    for b in baris:
        if isinstance(b,(int,float)):
            dur=float(b); start,end,spk=t,t+dur,None
        elif isinstance(b,dict):
            start=_ambil(b,('start','mulai','t0','awal','start_time'))
            end=_ambil(b,('end','selesai','t1','akhir','end_time'))
            dur=_ambil(b,('durasi','duration','dur','lama','length'))
            spk=_norm(_ambil(b,('speaker','pembicara','nama','karakter','voice','sp')))
            start=float(start) if start is not None else t
            if end is not None: end=float(end)
            elif dur is not None: end=start+float(dur)
            else: return None,f'baris tanpa end/durasi: {b}'
        else: return None,f'baris tidak dikenal: {b!r}'
        if end<=start: return None,f'baris end<=start: {b}'
        segs.append(dict(start=start,end=end,speaker=spk)); t=end
    if len(segs)!=N_BARIS:
        print(f'PERINGATAN timeline {len(segs)} baris, target {N_BARIS}')
    # Waktu ABSOLUT timeline VO (head 0,4 dtk + tail s.d. total 120,405):
    # jangan digeser, total frame harus sama dengan durasi dialog-mix.wav.
    total=data.get('total') if isinstance(data,dict) else None
    for s in segs: s['vo_start'],s['vo_end']=s['start'],s['end']
    for i,s in enumerate(segs):
        if i+1<len(segs): s['end']=segs[i+1]['start']
    if total: segs[-1]['end']=float(total)
    return segs,'timeline.json'

SEGS,SUMBER=baca_timeline()
if SEGS is None:
    print(f'TIMELINE DUMMY 3,5 dtk/baris ({SUMBER}) — final wajib timeline asli')
    SEGS=[dict(start=3.5*i,end=3.5*(i+1),speaker=None) for i in range(N_BARIS)]
else:
    print(f'TIMELINE ASLI dari {SUMBER}')
for i,s in enumerate(SEGS):
    if s['speaker'] is None: s['speaker']=PEMBICARA_BAKU[i%len(PEMBICARA_BAKU)]
    s['f0']=int(round(s['start']*FPS))+1
    s['f1']=int(round(s['end']*FPS))
    s['f_vo_start']=int(round(s.get('vo_start',s['start'])*FPS))+1
    s['f_vo_end']=int(round(s.get('vo_end',s['end'])*FPS))
    if s['f1']<s['f0']: s['f1']=s['f0']
SEGS[0]['f0']=1  # head VO: shot pembuka sudah tampil sejak frame 1
SEGS[-1]['f1']=int(math.ceil(SEGS[-1]['end']*FPS))
TOTAL_FRAME=SEGS[-1]['f1']  # ceil(120,405x24)=2890 frame
sc.frame_start,sc.frame_end=1,TOTAL_FRAME
print(f'TOTAL {TOTAL_FRAME} frame = {TOTAL_FRAME/FPS:.2f} dtk @ {FPS} fps, {len(SEGS)} baris')
SHOT_OF_LINE={}
for si,sh in enumerate(SHOTS,1):
    a,b=sh['baris']
    for ln in range(a,b+1): SHOT_OF_LINE[ln]=si
    f0=SEGS[a-1]['f0']; f1=SEGS[min(b,len(SEGS))-1]['f1']
    print(f"  shot{si:02d} baris {a}-{b} frame {f0}-{f1} [{sh['framing']}]")

# ---------- helper pose (dari pipeline semen) ----------
def _tup(v): return tuple(float(x) for x in v)
def norm_pose(p):
    return dict(pinggang=_tup(p['pinggang']),kepala=_tup(p['kepala']),
        lengan={s:(_tup(t),_tup(a),g) for s,(t,a,g) in p['lengan'].items()},
        kaki={s:_tup(v) for s,v in p['kaki'].items()})
def campur_pose(pa,pb,t):
    pa,pb=norm_pose(pa),norm_pose(pb)
    L=lambda a,b: tuple(a[i]+(b[i]-a[i])*t for i in range(len(a)))
    return dict(pinggang=L(pa['pinggang'],pb['pinggang']),
        kepala=L(pa['kepala'],pb['kepala']),
        lengan={s:(L(pa['lengan'][s][0],pb['lengan'][s][0]),
                   L(pa['lengan'][s][1],pb['lengan'][s][1]),pb['lengan'][s][2])
                for s in (-1,1)},
        kaki={s:L(pa['kaki'][s],pb['kaki'][s]) for s in (-1,1)})
def pose_antisipasi(k,target):
    p=campur_pose(pose_berdiri(k),target,0.30)
    pg,kp=p['pinggang'],p['kepala']
    p['pinggang']=(pg[0]-7,pg[1],pg[2]*0.5); p['kepala']=(kp[0]-4,kp[1],kp[2])
    return p
def pose_overshoot(k,target):
    p=campur_pose(pose_berdiri(k),target,1.16)
    pg=p['pinggang']; p['pinggang']=(pg[0]+4,pg[1],pg[2]); return p
def kunci_pose(k,p,frame,bob=0.0):
    terapkan_pose(k,p,frame)
    if bob:
        k.pinggul.location.z+=bob; k.pinggul.keyframe_insert('location',frame=frame)
def kunci_root(k,loc,yaw_deg,frame):
    k.root.location=loc; k.root.rotation_euler=(0,0,rad(yaw_deg))
    k.root.keyframe_insert('location',frame=frame)
    k.root.keyframe_insert('rotation_euler',frame=frame)
POLA_MULUT={'tertawa':['tertawa','buka','tertawa','senyum'],
 'kaget':['kaget','buka','bulat','buka'],
 'senyum':['buka','bulat','senyum','buka','tutup','buka'],
 'marah':['marah','buka','marah','bulat']}
def animasi_mulut(k,basis,f0,f1,fase=0):
    pola=POLA_MULUT.get(basis,POLA_MULUT['senyum'])
    frames=list(range(f0+3,f1,3))+[f1]; sebelum=basis
    for n,f in enumerate(frames):
        bentuk=pola[(fase+n)%len(pola)]
        k.bobot_mulut={bentuk:1.0}; atur_mulut(k,k.bobot_mulut)
        for nm in {sebelum,bentuk}:
            if nm in k.kunci: k.kunci[nm].keyframe_insert('value',frame=f)
        k.lidah.keyframe_insert('location',frame=f)
        k.lidah.keyframe_insert('scale',frame=f)
        k.frame_mulut=f; sebelum=bentuk
def kunci_pose_ulang(k,frame):
    k.pinggul.keyframe_insert('location',frame=frame)
    putar=[k.pinggang,k.kepala]
    for s in (-1,1):
        putar+=[k.bahu[s],k.siku[s],k.paha[s],k.lutut[s],k.ankle[s]]+k.jari[s]
    for ob in putar: ob.keyframe_insert('rotation_euler',frame=frame)
def transisi_pose(k,target,f0,f1,bicara=False,overshoot=True):
    if not bicara and overshoot:
        kunci_pose(k,target,f0); kunci_pose_ulang(k,f1); return f0
    trans=min(11,max(4,round((f1-f0+1)*0.28)))
    f_settle=f0+trans
    kunci_pose(k,pose_antisipasi(k,target),f0)
    if overshoot: kunci_pose(k,pose_overshoot(k,target),f0+round(trans*0.62))
    kunci_pose(k,target,f_settle); kunci_pose_ulang(k,f1)
    if bicara:
        dasar=k.kepala.rotation_euler.copy(); f=f_settle+6
        while f<=f1:
            k.kepala.rotation_euler=dasar
            k.kepala.rotation_euler.x+=rad(3.0*math.sin(2*math.pi*(f-f0)/10))
            k.kepala.keyframe_insert('rotation_euler',frame=f); f+=6
        k.kepala.rotation_euler=dasar
    return f_settle

# dialog berhadapan: target lawan bicara / telur / ayam / kamera
TELUR=(0.05,-0.02); AYAM=(2.85,-1.95); KAMERA=(0.0,-6.0)
TARGET_HADAP=[]
for si in range(1,len(SHOTS)+1):
    if si in (8,16): TARGET_HADAP.append(dict(udin=TELUR,busri='udin'))
    elif si in (3,13): TARGET_HADAP.append(dict(udin=AYAM,busri=AYAM))
    elif si in (9,22): TARGET_HADAP.append(dict(udin=KAMERA,busri=KAMERA))
    else: TARGET_HADAP.append(dict(udin='busri',busri='udin'))
def yaw_hadap(sh,idx,nm):
    tgt=TARGET_HADAP[idx-1][nm]
    tx,ty=sh['pos'][tgt][:2] if isinstance(tgt,str) else tgt
    x,y,_=sh['pos'][nm]
    mau=math.degrees(math.atan2(tx-x,-(ty-y)))
    total=max(-65.0,min(65.0,mau))
    badan=max(-35.0,min(35.0,total))
    toleh=max(-30.0,min(30.0,total-badan))
    return badan,toleh
def animasi_kedip(k,f_awal,periode):
    mata=list(getattr(k,'mata',{}).values())
    if not mata: return
    f=f_awal
    while f<=TOTAL_FRAME:
        for df,sz in ((-2,1.0),(0,0.12),(2,1.0)):
            ff=f+df
            if 1<=ff<=TOTAL_FRAME:
                for m in mata:
                    m.scale=(1.0,1.0,sz); m.keyframe_insert('scale',frame=ff)
        f+=periode
    for m in mata: m.scale=(1.0,1.0,1.0)

AUDIT_FRAME=[]
SIKLUS=['lambai','tunjuk','jalan','tepuk','mikir','pinggang','angkat2','silang']
shot_aktif=None
for li,seg in enumerate(SEGS,1):
    idx=SHOT_OF_LINE.get(li,len(SHOTS)); sh=SHOTS[idx-1]
    f0,f1=seg['f0'],seg['f1']; pembicara=seg['speaker']
    if idx!=shot_aktif:
        shot_aktif=idx
        a,b=sh['baris']
        sf0=SEGS[a-1]['f0']; sf1=SEGS[min(b,len(SEGS))-1]['f1']
        for nm,k in chars.items():
            x,y,_=sh['pos'][nm]
            if idx==16 and nm=='busri': x,y=2.65,0.35
            if idx==21 and nm=='udin': x,y=-0.85,-1.95
            yaw,_t=yaw_hadap(sh,idx,nm)
            zz=0.54 if nm=='busri' and y>1.2 else 0.06
            kunci_root(k,(x,y,zz),yaw,sf0); kunci_root(k,(x,y,zz),yaw,sf1)
            set_ekspresi(k,sh['eks'][nm],sf0)
        cam.lens=sh['lens']; camob.location=sh['cam']
        camob.rotation_euler=(Vector(sh['tgt'])-Vector(sh['cam'])).to_track_quat('-Z','Y').to_euler()
        for f in (sf0,sf1):
            camob.keyframe_insert('location',frame=f)
            camob.keyframe_insert('rotation_euler',frame=f)
            cam.keyframe_insert('lens',frame=f)
        for j,(k,(x,y,yaw)) in enumerate(pendukung):
            if k.cfg['nama']=='pejalan':
                kunci_root(k,(-4.6,y,0.06),90,sf0); kunci_root(k,(4.6,y,0.06),90,sf1)
                f=sf0; langkah=0
                while f<sf1:
                    kunci_pose(k,pose_jalan(k,0.9+langkah*math.pi),f,bob=0.02*(langkah%2))
                    langkah+=1; f+=7
                kunci_pose(k,pose_jalan(k,0.9+langkah*math.pi),sf1)
            else:
                kunci_root(k,(x,y,0.06),yaw,sf0); kunci_root(k,(x,y,0.06),yaw,sf1)
                set_ekspresi(k,k.cfg['ekspresi'],sf0)
                transisi_pose(k,pose_custom(k,SIKLUS[(idx+j*2)%len(SIKLUS)]),
                              sf0,sf1,overshoot=False)
        AUDIT_FRAME+=[(min(sf0+11,sf1),f'shot{idx:02d} settle'),
                      (sf1,f'shot{idx:02d} akhir')]
    # pose tokoh utama per baris: pembicara gestur, pendengar diam
    for nm,k in chars.items():
        target=pose_custom(k,sh['pose'][nm])
        _yb,toleh=yaw_hadap(sh,idx,nm)
        ax,ay,az=target['kepala']
        target['kepala']=(ax,ay,max(-55.0,min(55.0,toleh+az*0.3)))
        bicara=(pembicara==nm or pembicara=='semua')
        if li==sh['baris'][0] or bicara:
            transisi_pose(k,target,f0,f1,bicara=bicara)
        if bicara:
            f_mulut0=max(f0,seg.get('f_vo_start',f0))
            f_mulut1=max(f_mulut0+3,min(seg['f_vo_end'],f1))
            animasi_mulut(k,sh['eks'][nm],f_mulut0,f_mulut1,fase=0 if nm=='udin' else 2)
            if f_mulut1<f1: set_ekspresi(k,sh['eks'][nm],f1)

for _nm,_off,_per in (('udin',41,83),('busri',97,97)):
    animasi_kedip(chars[_nm],_off,_per)
for _j,(_k,_pos) in enumerate(pendukung):
    animasi_kedip(_k,61+_j*37,89+_j*11)

# mobil lewat +X loop, roda berputar
MOBIL_V,MOBIL_RENTANG,MOBIL_OFFSET=3.6,19.0,6.0
def mobil_x(t): return -MOBIL_RENTANG/2+((t*MOBIL_V+MOBIL_OFFSET)%MOBIL_RENTANG)
frame_mobil=set()
for seg in SEGS: frame_mobil.update((seg['f0'],seg['f1']))
n=1
while True:
    f_wrap=int(math.ceil(((MOBIL_RENTANG*n-MOBIL_OFFSET)/MOBIL_V)*FPS))+1
    if f_wrap>TOTAL_FRAME: break
    frame_mobil.update((f_wrap-1,f_wrap)); n+=1
for f in sorted(x for x in frame_mobil if 1<=x<=TOTAL_FRAME):
    mx=mobil_x((f-1)/FPS)
    mobil_root.location=(mx,-4.7,0.03); mobil_root.keyframe_insert('location',frame=f)
    for poros in roda_mobil:
        poros.rotation_euler=(0,-mx/0.34,0); poros.keyframe_insert('rotation_euler',frame=f)

# ayam hidup: patuk berkala, berkokok di shot ayam, langkah kecil bolak-balik
for f in range(1,TOTAL_FRAME+1,6):
    t=(f-1)/FPS
    li=min(len(SEGS),int(t//3.5)+1) if SUMBER.startswith('timeline') is False else None
    # mode ayam dari shot baris yang sedang berjalan
    seg_now=next((s for s in SEGS if s['f0']<=f<=s['f1']),SEGS[-1])
    idx_now=SHOT_OF_LINE.get(SEGS.index(seg_now)+1,len(SHOTS))
    mode=SHOTS[idx_now-1]['ayam']
    if mode=='berkokok':
        ayam_kepala.rotation_euler=(rad(-52+7*math.sin(t*7)),0,0)
    elif mode=='waspada':
        ayam_kepala.rotation_euler=(rad(-8),0,rad(24*math.sin(t*2.2)))
    else:
        ayam_kepala.rotation_euler=(rad(20+30*max(0,math.sin(t*5.2))),0,0)
    ayam_kepala.keyframe_insert('rotation_euler',frame=f)
    ayam_root.location=(2.85+0.35*math.sin(t*0.45),-1.95+0.18*math.sin(t*0.9),0.06)
    ayam_root.rotation_euler=(0,0,rad(-25+35*math.cos(t*0.45)))
    ayam_root.keyframe_insert('location',frame=f)
    ayam_root.keyframe_insert('rotation_euler',frame=f)
    for s in (-1,1):
        ayam_kaki[s].rotation_euler=(rad(16*math.sin(t*6+s*math.pi)),0,0)
        ayam_kaki[s].keyframe_insert('rotation_euler',frame=f)
# uap naik berulang
for i,ob in enumerate(uap):
    for f in range(1,TOTAL_FRAME+1,12):
        ph=((f/FPS)*0.35+i*0.2)%1.0
        ob.location=(0.44+0.10*math.sin(ph*9+i),0.55,2.08+ph*1.05)
        s=0.7+ph*0.9; ob.scale=(s,s,s)
        ob.keyframe_insert('location',frame=f); ob.keyframe_insert('scale',frame=f)

def set_linear(ob,paths):
    ad=ob.animation_data
    if not ad or not ad.action: return
    act=ad.action; fcurves=[]
    if hasattr(act,'fcurves'): fcurves=list(act.fcurves)
    else:
        for layer in act.layers:
            for strip in layer.strips:
                for cb in strip.channelbags: fcurves+=list(cb.fcurves)
    for fc in fcurves:
        if fc.data_path in paths:
            for kp in fc.keyframe_points: kp.interpolation='LINEAR'
set_linear(mobil_root,{'location'})
for poros in roda_mobil: set_linear(poros,{'rotation_euler'})
for k,_ in pendukung:
    if k.cfg['nama']=='pejalan': set_linear(k.root,{'location'})

bpy.context.view_layer.update()
print('KEYFRAME SELESAI',flush=True)

if MODE=='info':
    print('MODE info: tidak merender. Pakai: anim START END OUTDIR SAMPLES | audit')
elif MODE=='audit':
    if audit is None: print('AUDIT TIDAK TERSEDIA'); sys.exit(1)
    total=0
    for f,label in AUDIT_FRAME:
        sc.frame_set(f)
        try:
            temuan=audit.audit_shot(karakter=['udin_root','busri_root']+
                [k.cfg['nama']+'_root' for k,_ in pendukung],kamera=camob,label=label)
        except Exception as e: temuan=[('AUDIT GAGAL',str(e))]
        total+=len(temuan)
        print(f'AUDIT f{f} [{label}]:',temuan if temuan else 'BERSIH')
    print(f'AUDIT SELESAI: {len(AUDIT_FRAME)} keyframe, total temuan {total}')
elif MODE=='anim':
    if len(argv)<5: print('Pakai: anim START END OUTDIR SAMPLES'); sys.exit(2)
    start,end,outdir,samples=int(argv[1]),int(argv[2]),argv[3],int(argv[4])
    os.makedirs(outdir,exist_ok=True); sc.cycles.samples=samples
    print(f'RENDER frame {start}-{end} -> {outdir}/f%05d.png samples={samples}')
    for f in range(start,end+1):
        t0=time.time(); sc.frame_set(f)
        sc.render.filepath=os.path.join(outdir,f'f{f:05d}.png')
        bpy.ops.render.render(write_still=True)
        print(f'FRAME {f}/{end} selesai {time.time()-t0:.1f} dtk',flush=True)
    print('RENDER CHUNK SELESAI')
else:
    print(f'Mode tidak dikenal: {MODE}'); sys.exit(2)
