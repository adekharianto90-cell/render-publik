# animasi.py — animasi render penuh Kursi Plastik (22 shot, 46 baris, 24 fps)
# Basis: buat_stills.py (dunia+SHOTS, di-exec sampai loop still).
# Timeline: timeline.json (agen VO) 46 baris; tiap shot menutup rentang
# baris di SHOTS[i]['baris']. Kamera/pose berganti per shot (hard cut),
# mulut pembicara berganti per baris. Tanpa timeline.json: dummy
# 3,5 dtk/baris (tes saja; final wajib timeline asli).
# Pakai: blender -b --python animasi.py -- anim START END OUTDIR SAMPLES
#        blender -b --python animasi.py -- audit | info
# Gerak: pose-to-pose 0,45 dtk (anticipation->overshoot->settle),
# pendengar diam, kedip tidak serempak (udin 41/83, roni 67/89, butati 97/97),
# dialog berhadapan (badan+toleh kepala ke lawan, total maks 65 deg),
# pendukung beraksi sendiri tiap shot, pejalan berjalan translasi,
# kursi/lap bergerak, uap naik, mobil lewat +X roda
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

N_BARIS=46
PEMBICARA_BAKU=['roni','udin','roni','udin','roni','udin','butati','udin','butati','udin','roni','udin','butati','roni','udin','roni','udin','butati','udin','roni','udin','roni','udin','roni','udin','butati','udin','roni','udin','butati','udin','roni','roni','udin','roni','udin','roni','udin','roni','udin','roni','udin','butati','udin','roni','semua']
def _norm(v):
    if not v: return None
    s=str(v).strip().lower()
    if 'semua' in s: return 'semua'
    if 'tati' in s or 'butati' in s or 'bu ' in s: return 'butati'
    if 'roni' in s: return 'roni'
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
TOTAL_FRAME=SEGS[-1]['f1']  # ceil(total timeline x24) frame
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
        kaki={s:_tup(v) for s,v in p['kaki'].items()},
        duduk_z=p.get('duduk_z'))
def campur_pose(pa,pb,t):
    pa,pb=norm_pose(pa),norm_pose(pb)
    L=lambda a,b: tuple(a[i]+(b[i]-a[i])*t for i in range(len(a)))
    dz=None
    if pa.get('duduk_z') is not None or pb.get('duduk_z') is not None:
        # interpolasi tinggi pinggul duduk dari tinggi berdiri +-0,47
        za=pa['duduk_z'] if pa.get('duduk_z') is not None else 0.47
        zb=pb['duduk_z'] if pb.get('duduk_z') is not None else 0.47
        dz=za+(zb-za)*t
    return dict(pinggang=L(pa['pinggang'],pb['pinggang']),
        kepala=L(pa['kepala'],pb['kepala']),
        lengan={s:(L(pa['lengan'][s][0],pb['lengan'][s][0]),
                   L(pa['lengan'][s][1],pb['lengan'][s][1]),pb['lengan'][s][2])
                for s in (-1,1)},
        kaki={s:L(pa['kaki'][s],pb['kaki'][s]) for s in (-1,1)},
        duduk_z=dz)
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
_tapak_asli=tapak
def kunci_pose_cepat(k,p,frame,bob=0.0):
    globals()['tapak']=lambda kk: None
    try: terapkan_pose(k,p,frame)
    finally: globals()['tapak']=_tapak_asli
    k.pinggul.location.z=k.hip_z+bob
    k.pinggul.keyframe_insert('location',frame=frame)
def kunci_root(k,loc,yaw_deg,frame,pitch_deg=0):
    k.root.location=loc; k.root.rotation_euler=(rad(pitch_deg),0,rad(yaw_deg))
    k.root.keyframe_insert('location',frame=frame)
    k.root.keyframe_insert('rotation_euler',frame=frame)
POLA_MULUT={'tertawa':['tertawa','buka','tertawa','senyum'],
 'kaget':['kaget','buka','bulat','buka'],
 'senyum':['buka','bulat','senyum','buka','tutup','buka'],
 'marah':['marah','buka','marah','bulat']}
def animasi_mulut(k,basis,f0,f1,fase=0):
    pola=POLA_MULUT.get(basis,POLA_MULUT['senyum'])
    frames=list(range(f0+4,f1,4))+[f1]; sebelum=basis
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

# dialog berhadapan: target dari SHOTS[i]['hadap'] (lawan/kursi/kamera)
KAMERA=(0.0,-6.0)
def target_hadap(idx,nm):
    sh=SHOTS[idx-1]; t=sh['hadap'].get(nm,'udin' if nm!='udin' else 'roni')
    if t=='kursi': return kursi_transform(sh)[0][:2]
    if t=='kamera': return KAMERA
    return sh['pos'][t][:2]
def yaw_hadap(sh,idx,nm):
    tx,ty=target_hadap(idx,nm)
    x,y,_=sh['pos'][nm]
    mau=math.degrees(math.atan2(tx-x,-(ty-y)))
    total=max(-65.0,min(65.0,mau))
    # PATEN dialog tidak saling menutupi (31 Des): formasi V terbuka
    # ke kamera — dada cheat 20-35 deg ke kamera (badan hanya sebagian
    # menghadap lawan), kepala/mata menoleh penuh ke lawan bicara.
    # Posisi tokoh sudah staggered beda depth (Udin y-1,35 / Roni
    # y-1,72 / Bu Tati y-1,15) dan kamera selalu di sisi yang sama
    # (aturan 180 deg, kiri-kanan konsisten antar-shot).
    badan=max(-28.0,min(28.0,total*0.45))
    if sh['pose'][nm] in ('duduk_kursi','mau_duduk'):
        badan=-8.0  # badan sejajar kursi, pantat di atas dudukan
    toleh=max(-37.0,min(37.0,total-badan))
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
SIKLUS=['lambai','tunjuk','hitung','tepuk','mikir','pinggang','angkat2','silang']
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
            yaw,_t=yaw_hadap(sh,idx,nm)
            zz=0.06  # duduk dikunci duduk_z seat-raycast, bukan root diturunkan
            TRANSISI={(1,'udin'),(12,'udin'),(15,'udin'),(16,'udin'),(17,'roni'),(18,'roni'),(19,'roni')}
            if (idx,nm) in TRANSISI and idx>1:
                px,py,_=SHOTS[idx-2]['pos'][nm]
                pzz=0.06
                kunci_root(k,(px,py,pzz),yaw,sf0)
            elif idx==1 and nm=='udin':
                kunci_root(k,(x-1.6,y,zz),yaw,sf0)
            else:
                kunci_root(k,(x,y,zz),yaw,sf0)
            if sh['pose'][nm]=='jatuh':  # roboh cekatan: terbaring penuh <0,8 dtk lalu tahan
                kunci_root(k,(x,y,0.10),yaw,min(sf0+18,sf1),pitch_deg=-72)
                kunci_root(k,(x,y,0.10),yaw,sf1,pitch_deg=-72)
            else:
                kunci_root(k,(x,y,zz),yaw,sf1)
            set_ekspresi(k,sh['eks'][nm],sf0)
        cam.lens=sh['lens']; camob.location=sh['cam']
        # PATEN dialog: DOF tipis, fokus di target shot agar wajah
        # pembicara jadi pusat perhatian (foreground OTS blur halus).
        try:
            cam.dof.use_dof=True
            cam.dof.focus_distance=(Vector(sh['tgt'])-Vector(sh['cam'])).length
            cam.dof.aperture_fstop=4.0
        except Exception: pass
        camob.rotation_euler=(Vector(sh['tgt'])-Vector(sh['cam'])).to_track_quat('-Z','Y').to_euler()
        for f in (sf0,sf1):
            camob.keyframe_insert('location',frame=f)
            camob.keyframe_insert('rotation_euler',frame=f)
            cam.keyframe_insert('lens',frame=f)
        # PATEN camera shake (31 Des): guncangan kecil meluruh hanya saat
        # kursi oleng (shot11) dan roboh menghantam tanah (shot12).
        if idx in (11,12):
            _base=Vector(sh['cam']); _amp=0.008 if idx==11 else 0.025
            _mulai=sf0+(6 if idx==11 else 16)
            for _i,_df in enumerate(range(0,13,2)):
                _f=min(_mulai+_df,sf1); _s=_amp*(1-_df/14)
                camob.location=_base+Vector((_s*(1 if _i%2 else -1),0,_s*0.6*(1 if _i%3 else -1)))
                camob.keyframe_insert('location',frame=_f)
            camob.location=_base
            camob.keyframe_insert('location',frame=min(_mulai+14,sf1))
        kloc,krot=kursi_transform(sh)
        if idx>1 and SHOTS[idx-2]['kursi']!=sh['kursi']:
            ploc,prot=kursi_transform(SHOTS[idx-2])
            kursi_root.location=ploc; kursi_root.rotation_euler=tuple(rad(a) for a in prot)
            kursi_root.keyframe_insert('location',frame=sf0)
            kursi_root.keyframe_insert('rotation_euler',frame=sf0)
        kursi_root.location=kloc; kursi_root.rotation_euler=tuple(rad(a) for a in krot)
        if sh['kursi']=='goyang':  # OLENG berosilasi cekatan di bawah Udin duduk
            for _df,_roll in ((0,0),(6,11),(12,-7),(18,13),(24,-5)):
                kursi_root.rotation_euler=(0,rad(_roll),rad(-8))
                kursi_root.keyframe_insert('rotation_euler',frame=min(sf0+_df,sf1))
            kursi_root.rotation_euler=tuple(rad(a) for a in krot)
        _f_akhir=min(sf0+18,sf1) if sh['kursi']=='miring' else sf1  # roboh <0,8 dtk
        kursi_root.keyframe_insert('location',frame=sf0 if idx==1 else _f_akhir)
        kursi_root.keyframe_insert('rotation_euler',frame=sf0 if idx==1 else _f_akhir)
        kursi_root.keyframe_insert('location',frame=sf1)
        kursi_root.keyframe_insert('rotation_euler',frame=sf1)
        for j,(k,(x,y,yaw)) in enumerate(pendukung):
            if k.cfg['nama']=='pejalan':
                # MELANGKAH sungguhan: 1,25 m/dtk, fase kaki dari jarak
                # (langkah 0,34 m), root+pose dikunci tiap 3 frame.
                _dur=(sf1-sf0+1)/FPS; _jarak=min(6.6,1.25*_dur); _x0=-_jarak/2
                f=sf0
                while f<=sf1:
                    _u=(f-sf0)/max(1,(sf1-sf0)); _x=_x0+_jarak*_u
                    kunci_root(k,(_x,y,0.06),90,f)
                    _fase=(_x-_x0)/0.34*math.pi
                    kunci_pose_cepat(k,pose_jalan(k,_fase),f,
                               bob=-0.052+0.018*abs(math.sin(_fase)))
                    f+=4
                kunci_root(k,(_x0+_jarak,y,0.06),90,sf1)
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
        elif f1-f0>20:
            # PATEN reaction beat (31 Des): pendengar mengangguk kecil
            # sekali di awal baris lawan bicara, lalu tahan (tidak diam
            # patung, tidak bergerak yang tidak perlu).
            kunci_pose(k,target,f0)
            _reaksi=dict(target); _hx,_hy,_hz=target['kepala']
            _reaksi['kepala']=(_hx+6,_hy,_hz)
            kunci_pose(k,_reaksi,min(f0+5,f1))
            kunci_pose(k,target,min(f0+13,f1)); kunci_pose_ulang(k,f1)
        if bicara:
            # PATEN suara alami: mulut membentuk huruf 2 frame
            # mendahului bunyi (lip-sync manusiawi).
            f_mulut0=max(f0,seg.get('f_vo_start',f0)-2)
            f_mulut1=max(f_mulut0+3,min(seg['f_vo_end'],f1))
            animasi_mulut(k,sh['eks'][nm],f_mulut0,f_mulut1,fase={'udin':0,'roni':2,'butati':1}[nm])
            if f_mulut1<f1: set_ekspresi(k,sh['eks'][nm],f1)


# ===== MELANGKAH + KURSI DITENTENG (perbaikan 31 Des) =====
# Tokoh yang posisinya berubah antar-shot BERJALAN ke posisi baru di
# awal shot (fase kaki dari jarak tempuh, langkah 0,34 m, bob badan,
# yaw menghadap arah jalan lalu berputar ke lawan bicara) — bukan
# meluncur/bergeser dengan kaki diam. Kursi 'dibawa' mengikuti root
# Udin tiap 3 frame (ditenteng di depan, genggaman rel atas tetap),
# diletakkan dengan tangan di shot3, diangkat lagi di shot13 —
# kursi tidak pernah bergeser sendiri.
def _shot_frames(idx):
    a,b=SHOTS[idx-1]['baris']
    return SEGS[a-1]['f0'],SEGS[min(b,len(SEGS))-1]['f1']
def _pose_target(idx,nm):
    sh=SHOTS[idx-1]; target=pose_custom(chars[nm],sh['pose'][nm])
    _yb,toleh=yaw_hadap(sh,idx,nm)
    ax,ay,az=target['kepala']
    target['kepala']=(ax,ay,max(-55.0,min(55.0,toleh+az*0.3)))
    return target
def _jalan_ke(idx,nm,dari,ke):
    sh=SHOTS[idx-1]; k=chars[nm]; sf0,sf1=_shot_frames(idx)
    dx,dy=ke[0]-dari[0],ke[1]-dari[1]; jarak=math.hypot(dx,dy)
    if jarak<0.22: return None
    # lintasan yang menembus kursi aktor: memutar lewat depannya
    _titik=[dari,ke]
    _cx,_cy=0.1,-1.25
    _t=max(0.0,min(1.0,((_cx-dari[0])*dx+(_cy-dari[1])*dy)/max(1e-6,jarak*jarak)))
    _dekat=math.hypot(dari[0]+dx*_t-_cx,dari[1]+dy*_t-_cy)
    if _dekat<0.62 and not (sh['kursi']=='dibawa'):
        _titik=[dari,((dari[0]+ke[0])/2,-2.18),ke]
        jarak=sum(math.hypot(_titik[i+1][0]-_titik[i][0],
                             _titik[i+1][1]-_titik[i][1]) for i in range(2))
    dur=int(max(16,min(44,round(jarak/1.05*FPS))))
    dur=min(dur,max(12,(sf1-sf0)*2//3)); f_akhir=sf0+dur
    yaw_jalan=math.degrees(math.atan2(dx,-dy))
    yaw_dialog,_t=yaw_hadap(sh,idx,nm)
    if sh['pose'][nm] in ('duduk_kursi','mau_duduk'): yaw_dialog=-8.0
    # selisih yaw terpendek
    while yaw_dialog-yaw_jalan>180: yaw_dialog-=360
    while yaw_dialog-yaw_jalan<-180: yaw_dialog+=360
    target=_pose_target(idx,nm)
    f=sf0
    while f<=f_akhir:
        u=(f-sf0)/max(1,dur); ue=u*u*(3-2*u)*0.35+u*0.65
        # posisi sepanjang polyline (mungkin memutar depan kursi)
        _sisa=jarak*ue; x,y=ke; _seg_yaw=yaw_jalan
        for _i in range(len(_titik)-1):
            _ax,_ay=_titik[_i]; _bx,_by=_titik[_i+1]
            _seg=math.hypot(_bx-_ax,_by-_ay)
            if _sisa<=_seg or _i==len(_titik)-2:
                _v=_sisa/max(1e-6,_seg)
                x,y=_ax+(_bx-_ax)*_v,_ay+(_by-_ay)*_v
                _seg_yaw=math.degrees(math.atan2(_bx-_ax,-(_by-_ay)))
                break
            _sisa-=_seg
        putar=max(0.0,min(1.0,(u-0.65)/0.35))
        yaw=_seg_yaw+(yaw_dialog-_seg_yaw)*(putar*putar*(3-2*putar))
        kunci_root(k,(x,y,0.06),yaw,f)
        fase=jarak*ue/0.34*math.pi
        jalan=pose_jalan(k,fase)
        p=dict(target); p['kaki']=jalan['kaki']
        if sh['pose'][nm]=='bawa_kursi':
            p['lengan']=pose_custom(k,'bawa_kursi')['lengan']
        elif sh['pose'][nm] in ('duduk_kursi','mau_duduk','jatuh','lap'):
            p['lengan']=jalan['lengan']; p['duduk_z']=None
            p['pinggang']=jalan['pinggang']
        kunci_pose_cepat(k,p,f,bob=-0.052*(1-u)+0.018*abs(math.sin(fase))*(1-u*0.5))
        f+=3
    kunci_root(k,(ke[0],ke[1],0.06),yaw_dialog,f_akhir)
    kunci_pose(k,target,f_akhir)
    return (sf0,f_akhir,dari,ke,yaw_jalan,yaw_dialog)
JALAN={}
for idx,sh in enumerate(SHOTS,1):
    for nm in chars:
        ke=sh['pos'][nm][:2]
        if idx==1:
            dari=(-3.9,-1.35) if nm=='udin' else ke
        else:
            dari=SHOTS[idx-2]['pos'][nm][:2]
        if sh['pose'][nm]=='jatuh': continue  # roboh, bukan berjalan
        hasil=_jalan_ke(idx,nm,dari,ke)
        if hasil: JALAN[(idx,nm)]=hasil
print('MELANGKAH:',sorted(JALAN.keys()))
def _pos_udin(idx,f):
    sh=SHOTS[idx-1]; pos=sh['pos']['udin'][:2]
    yaw,_t=yaw_hadap(sh,idx,'udin')
    ev=JALAN.get((idx,'udin'))
    if ev and f<=ev[1]:
        sf0,f_akhir,dari,ke,yaw_jalan,yaw_dialog=ev
        u=(f-sf0)/max(1,f_akhir-sf0); ue=u*u*(3-2*u)*0.35+u*0.65
        pos=(dari[0]+(ke[0]-dari[0])*ue,dari[1]+(ke[1]-dari[1])*ue)
        putar=max(0.0,min(1.0,(u-0.65)/0.35))
        yaw=yaw_jalan+(yaw_dialog-yaw_jalan)*(putar*putar*(3-2*putar))
    return pos,yaw
def _kursi_dibawa(idx,f):
    (ux,uy),yaw=_pos_udin(idx,f)
    # offset lokal (0,-1,191) diputar yaw badan; rel atas di genggaman
    ox=1.191*math.sin(rad(yaw)); oy=-1.191*math.cos(rad(yaw))
    bob=0.012*math.sin(f/3.0) if (idx,'udin') in JALAN and f<=JALAN[(idx,'udin')][1] else 0.0
    return (ux+ox,uy+oy,0.115+bob),(-25,0,yaw)
for idx in (1,2):  # kursi ditenteng mengikuti Udin sepanjang shot
    sf0,sf1=_shot_frames(idx); f=sf0
    while f<=sf1:
        kloc,krot=_kursi_dibawa(idx,f)
        kursi_root.location=kloc
        kursi_root.rotation_euler=tuple(rad(a) for a in krot)
        kursi_root.keyframe_insert('location',frame=f)
        kursi_root.keyframe_insert('rotation_euler',frame=f)
        f+=3
    kloc,krot=_kursi_dibawa(idx,sf1)
    kursi_root.location=kloc; kursi_root.rotation_euler=tuple(rad(a) for a in krot)
    kursi_root.keyframe_insert('location',frame=sf1)
    kursi_root.keyframe_insert('rotation_euler',frame=sf1)
# shot3: Udin MELETAKKAN kursi dengan dua tangan, lalu pegang pinggang
_sf0,_sf1=_shot_frames(3)
_awal_loc,_awal_rot=_kursi_dibawa(3,_sf0)
for _df in range(0,25,3):
    _u=_df/24; _ue=_u*_u*(3-2*_u)
    kursi_root.location=tuple(_awal_loc[i]+(KURSI_TANAH[i]-_awal_loc[i])*_ue
                              for i in range(3))
    kursi_root.rotation_euler=tuple(rad(_awal_rot[i]+((-8 if i==2 else 0)-_awal_rot[i])*_ue)
                                    for i in range(3))
    kursi_root.keyframe_insert('location',frame=_sf0+_df)
    kursi_root.keyframe_insert('rotation_euler',frame=_sf0+_df)
    if _df<24:
        kunci_pose(chars['udin'],pose_custom(chars['udin'],'bawa_kursi'),_sf0+_df)
kunci_pose(chars['udin'],_pose_target(3,'udin'),_sf0+27)
# shot13: Udin MENGANGKAT kursi roboh jadi tegak, lalu melapnya
_sf0,_sf1=_shot_frames(13)
_ploc,_prot=kursi_transform(SHOTS[11])  # miring/roboh shot12
for _df in range(0,37,3):
    _u=_df/36; _ue=_u*_u*(3-2*_u)
    kursi_root.location=tuple(_ploc[i]+(KURSI_TANAH[i]-_ploc[i])*_ue
                              +(0.10*math.sin(math.pi*_ue) if i==2 else 0)
                              for i in range(3))
    kursi_root.rotation_euler=tuple(rad(_prot[i]+((-8 if i==2 else 0)-_prot[i])*_ue)
                                    for i in range(3))
    kursi_root.keyframe_insert('location',frame=_sf0+_df)
    kursi_root.keyframe_insert('rotation_euler',frame=_sf0+_df)
    if _df<36:
        kunci_pose(chars['udin'],pose_custom(chars['udin'],'bawa_kursi'),_sf0+_df)
kunci_pose(chars['udin'],_pose_target(13,'udin'),_sf0+39)

for _nm,_off,_per in (('udin',41,83),('roni',67,89),('butati',97,97)):
    animasi_kedip(chars[_nm],_off,_per)
for _j,(_k,_pos) in enumerate(pendukung):
    animasi_kedip(_k,61+_j*37,89+_j*11)

# kendaraan SESEKALI lewat SANTAI sesuai cerita warung (bukan
# balapan): lurus di lajurnya, kecepatan tetap wajar (mobil
# 3,2 m/dtk, motor 4,0 m/dtk), tanpa zig-zag/yaw duluan/body
# roll/shake/trail. Roda berputar sudut=jarak/r, suspensi halus.
# Pengemudi hidup: inersia + micro-vibration tipis saja.
def _lewat(t,periode,offset,kecepatan,arah,rentang=27.0):
    ph=(t+offset)%periode; T=rentang/kecepatan
    if ph>T: return None
    return arah*(-rentang/2+kecepatan*ph)  # linear, kecepatan tetap
for f in range(1,TOTAL_FRAME+1,2):
    t=(f-1)/FPS
    mx=_lewat(t,26.0,3.0,3.2,1)
    if mx is None:
        mobil_root.location=(30,-4.7,-3); mobil_root.rotation_euler=(0,0,0)
    else:
        mobil_root.location=(mx,-4.7,0.03+0.006*math.sin(mx*3.0))
        mobil_root.rotation_euler=(0,0.004*math.sin(mx*3.0),0)
        for poros in roda_mobil:
            poros.rotation_euler=(0,-mx/0.34,0)
            poros.keyframe_insert('rotation_euler',frame=f)
    mobil_root.keyframe_insert('location',frame=f)
    mobil_root.keyframe_insert('rotation_euler',frame=f)
    tx=_lewat(t,21.0,11.0,4.0,-1)
    if tx is None:
        motor_root.location=(30,-3.85,-3); motor_root.rotation_euler=(0,0,0)
    else:
        motor_root.location=(tx,-3.85,0.03+0.005*math.sin(tx*4.0))
        motor_root.rotation_euler=(0,0.004*math.sin(tx*4.0),0)
        pengendara.root.rotation_euler=(0.02*math.sin(t*9),0,rad(-90))
        pengendara.root.location=(0.30,0,0.10+0.004*math.sin(t*11))
        pengendara.root.keyframe_insert('rotation_euler',frame=f)
        pengendara.root.keyframe_insert('location',frame=f)
        for poros in roda_motor:
            poros.rotation_euler=(0,-tx/0.26,0)
            poros.keyframe_insert('rotation_euler',frame=f)
    motor_root.keyframe_insert('location',frame=f)
    motor_root.keyframe_insert('rotation_euler',frame=f)

# kain lap menggosok dudukan saat shot lap
for f in range(1,TOTAL_FRAME+1,4):
    seg_now=next((sg for sg in SEGS if sg['f0']<=f<=sg['f1']),SEGS[-1])
    idx_now=SHOT_OF_LINE.get(SEGS.index(seg_now)+1,len(SHOTS))
    t=(f-1)/FPS
    if SHOTS[idx_now-1]['kursi']=='lap':
        lap_kain.location=(-0.18+0.05*math.sin(t*7),-0.05+0.04*math.cos(t*7),0.485)
        lap_kain.rotation_euler=(0,0,rad(15+25*math.sin(t*7)))
        lap_kain.scale=(1,1,1)
    else:
        lap_kain.location=(-0.18,-0.05,0.485); lap_kain.rotation_euler=(0,0,rad(15))
        lap_kain.scale=(0.001,0.001,0.001)
    lap_kain.keyframe_insert('location',frame=f)
    lap_kain.keyframe_insert('rotation_euler',frame=f)
    lap_kain.keyframe_insert('scale',frame=f)
# uap/asap KONSTAN: helai tipis memanjang naik menerus dari panci
# (9 helai) dan wajan (5), memudar lewat skala di awal/akhir siklus
# — bukan gumpalan putih yang muncul-hilang.
for i,ob in enumerate(uap):
    _wajan=i>=9; _j=i-9 if _wajan else i; _n=5 if _wajan else 9
    _bx,_by,_bz=(0.96,0.46,1.54) if _wajan else (0.44,0.55,2.06)
    _tinggi=0.55 if _wajan else 0.95
    for f in range(1,TOTAL_FRAME+1,6):
        ph=((f/FPS)*0.28+_j/_n)%1.0
        ob.location=(_bx+0.05*math.sin(ph*7+i)+0.06*ph,_by,_bz+ph*_tinggi)
        _fade=math.sin(math.pi*min(1.0,max(0.02,ph)))**0.7
        ob.scale=(0.6+ph*1.5,0.6+ph*1.5,max(0.05,_fade))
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
set_linear(mobil_root,{'location','rotation_euler'})
set_linear(motor_root,{'location','rotation_euler'})
for poros in roda_mobil+roda_motor: set_linear(poros,{'rotation_euler'})
for k,_ in pendukung:
    if k.cfg['nama']=='pejalan': set_linear(k.root,{'location'})
for _ob in uap: set_linear(_ob,{'location','scale'})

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
            temuan=audit.audit_shot(karakter=[nm+'_root' for nm in chars]+
                [k.cfg['nama']+'_root' for k,_ in pendukung],kamera=camob,label=label)
        except Exception as e: temuan=[('AUDIT GAGAL',str(e))]
        total+=len(temuan)
        print(f'AUDIT f{f} [{label}]:',temuan if temuan else 'BERSIH')
    print(f'AUDIT SELESAI: {len(AUDIT_FRAME)} keyframe, total temuan {total}')
elif MODE=='frames':
    outdir=argv[1]; samples=int(argv[2]); sc.cycles.samples=samples
    if len(argv)>4: sc.render.resolution_percentage=int(argv[4])
    os.makedirs(outdir,exist_ok=True)
    for f in [int(x) for x in argv[3].split(',')]:
        sc.frame_set(f); sc.render.filepath=os.path.join(outdir,f'qa{f:05d}.png')
        bpy.ops.render.render(write_still=True); print('QA FRAME',f,flush=True)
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
