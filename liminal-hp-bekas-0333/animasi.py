#!/usr/bin/env python3
"""Animasi penuh liminal found footage HP bekas Pak RT, 42 shot.
blender -b --factory-startup --python animasi.py -- total|audit [csv]|render S E OUT [samples] [lebar]|qa OUT samples lebar frame...
Timing: final/timeline.json bila ada, selain itu rencana naskah 105dtk.
Overlay REC/timestamp/baterai dibakar lokal saat mux (ffmpeg), bukan di frame.
Paten: outline freestyle, noise/bump, volumetric neon, wajah bercerita,
anti-tembus audit frame kunci, kamera goyang tangan found footage.
"""
import csv,json,math,os,sys
BASE=os.path.dirname(os.path.abspath(__file__))
for p in (BASE,os.path.join(BASE,"audit"),os.path.expanduser("~/workspace/bu-rukmini-es-batu"),os.path.expanduser("~/workspace/audit-anti-tembus")):
    if os.path.isdir(p): sys.path.insert(0,p)
import bpy
from mathutils import Vector
import scene_liminal_baru as B
import karakter_tokoh as KT
try: import audit_anti_tembus as AAT
except Exception as e: AAT=None; print("AUDIT_MODUL_GAGAL",e)
FPS=24; rad=math.radians
scene=bpy.context.scene; scene.render.fps=FPS
scene.cycles.adaptive_threshold=0.05; scene.cycles.max_bounces=3
cam=B.cam; CAST=B.CAST
RENCANA=[3.5,2,2,3.5,2,3,2,2.5,3,3,2,4.5,2.5,2.5,2,3,2,4,2.5,2,2.5,2,2,4,2.5,2.5,3,2,2.5,2,3,2.5,2,2,3,2,2.5,2,3,2,4,3.5]
def timeline():
    f=os.path.join(BASE,"final","timeline.json")
    if os.path.exists(f):
        d=json.load(open(f)); shots=d["shots"] if isinstance(d,dict) else d
        dur=[float(s.get("duration") or (s["end"]-s["start"])) for s in shots]
        if len(dur)==42: return dur
    return RENCANA
DUR=timeline(); STARTS=[]; _a=1
for d in DUR: STARTS.append(_a); _a+=max(1,round(d*FPS))
TOTAL=_a-1
# (locA,tgtA,locB,tgtB,lens,[(cast,x,y,yaw,eks)],fx)
M=lambda x,y,yaw=180,e="kaget":("marbot",x,y,yaw,e)
C=lambda x,y,yaw=50,e="senyum":("cerminwajah",x,y,yaw,e)
P=lambda x,y,yaw=180,e="kaget":("penonton",x,y,yaw,e)
SH=[
((-12,1.5,1.7),(-12,-0.7,0.5),(-12,0.9,1.45),(-12,-0.75,0.5),24,[],"hp"),
((-11.4,0.6,1.3),(-12,-0.6,0.52),(-11.7,0.35,1.2),(-12,-0.6,0.52),28,[],"hp"),
((-12,0.55,1.15),(-12,-0.55,0.55),(-12,0.15,1.0),(-12,-0.55,0.55),30,[],"hp"),
((0,1.8,1.75),(0,-13,1.1),(0,0.2,1.65),(0,-13,1.05),22,[],"neon"),
((2.6,-4.5,1.1),(-1,-11,0.15),(-2.4,-5.2,1.0),(-0.5,-11.5,0.15),24,[],""),
((1.9,-8.2,1.45),(-0.68,-11.3,0.25),(1.55,-8.7,1.35),(-0.68,-11.4,0.3),26,[],"sajadah"),
((-1.5,-7,1.6),(5.8,-9.2,1.2),(0.5,-7.5,1.6),(5.8,-9.2,1.2),24,[],"pintu"),
((-2.2,-10.2,1.7),(-4.4,-13.9,3.2),(-2.6,-10.6,1.85),(-4.4,-13.9,3.1),27,[],"speaker"),
((-3.1,-11.4,2.2),(-4.35,-13.85,3.05),(-3.35,-11.9,2.3),(-4.35,-13.85,3.0),30,[],"speaker"),
((1.7,-10.8,1.9),(3.6,-14,3.1),(2.3,-11.6,2.15),(3.6,-14,3.12),30,[],"jam"),
((12.6,3.5,1.65),(12,-14,1.2),(12.45,0.5,1.6),(12,-14,1.15),22,[],"koridor"),
((1.75,-7.4,1.5),(-0.68,-10.4,0.3),(1.6,-7.8,1.45),(-0.68,-10.45,0.3),25,[],"sujud"),
((0.9,-8.3,1.25),(-0.68,-10.55,0.28),(0.8,-8.5,1.2),(-0.68,-10.55,0.28),28,[],"sujud"),
((-2.6,-8.1,1.3),(-0.68,-10.2,0.25),(-1.9,-8.3,1.25),(-0.68,-10.2,0.25),26,[],"sujud"),
((1.4,-7.9,1.5),(-0.68,-10.4,0.3),(2.1,-6.9,1.6),(-0.68,-10.4,0.35),25,[],"mundur"),
((12.7,-1.5,1.65),(11.2,-10,0.9),(12.55,-3.2,1.6),(11.2,-10,0.85),23,[],"tetes"),
((11.6,-5.2,1.15),(10.18,-7.6,0.72),(11.45,-5.7,1.05),(10.18,-7.6,0.7),30,[],"tetes"),
((12.55,6.5,1.65),(11.9,-20,1.15),(12.5,2.5,1.62),(11.9,-20,1.1),21,[],"koridor"),
((12.9,-4,1.65),(10.4,-7.6,1.5),(12.7,-6.5,1.6),(10.4,-10.5,1.5),23,[],"tetes"),
((12.5,-5.5,1.62),(11.9,-18,1.1),(12.5,-5.55,1.62),(11.9,-18,1.1),22,[],"hening"),
((12.5,-5.5,1.62),(12,-18,1.1),(12.65,-4.6,1.65),(10.4,-1.8,0.95),23,[],"keran"),
((12.6,-4.4,1.65),(12,6,1.25),(12.6,-4.45,1.65),(12,6,1.25),22,[],"hening"),
((13.1,-3.4,1.65),(12,-6.2,1.25),(13.0,-3.7,1.62),(12,-6.2,1.25),24,[M(12,-6.2,205)],""),
((13.85,-9.55,1.75),(11.2,-6.3,1.35),(13.7,-9.35,1.73),(11.25,-6.6,1.35),18,[M(11.85,-5.85,-65),C(10.78,-7.0)],"cermin"),
((13.15,-8.75,1.72),(10.78,-7.0,1.4),(12.85,-8.55,1.7),(10.78,-7.0,1.42),24,[C(10.78,-7.0)],"cermin"),
((13.25,-8.95,1.7),(10.78,-7.0,1.42),(13.15,-8.9,1.7),(10.78,-7.0,1.42),24,[C(10.78,-7.0,50,"senyum")],"bisik"),
((12,-2.55,1.62),(12,-5.6,1.25),(12,-2.95,1.6),(12,-5.6,1.28),25,[M(12,-5.6,180,"kaget")],""),
((-3.6,-6.2,1.8),(-5.85,-8,1.8),(-4.1,-6.9,1.8),(-5.85,-8,1.8),26,[],"papan"),
((12.9,-5.1,1.35),(12.5,-7.5,0.08),(12.75,-5.6,1.2),(12.5,-7.5,0.08),27,[],"sandal"),
((12.55,9.5,1.7),(12.9,16.5,2.2),(12.55,10.2,1.68),(12.9,16.5,2.2),23,[],"tangga"),
((12,-2.9,1.62),(12,-5.6,1.3),(12,-3.2,1.62),(12,-5.6,1.3),26,[M(12,-5.6,180,"kaget")],"tatap"),
((12,-2.95,1.62),(12,-5.6,1.32),(12,-3.15,1.62),(12,-5.6,1.32),28,[M(12,-5.6,180,"kaget")],"bisik"),
((-11.2,0.7,1.35),(-12,-0.6,0.52),(-11.5,0.45,1.25),(-12,-0.6,0.52),28,[],"hp"),
((-11.5,0.45,1.25),(-12,-0.6,0.52),(-11.8,0.25,1.15),(-12,-0.6,0.52),30,[],"hp"),
((-18,1.9,1.85),(-18,-3,1.95),(-18,1.1,1.8),(-18,-3,2.0),25,[],"layar"),
((-18,0.9,1.8),(-18,-3,2.45),(-18,0.55,1.78),(-18,-3,2.5),29,[],"layar"),
((1.7,-10.8,1.9),(3.6,-14,3.1),(2.2,-11.5,2.1),(3.6,-14,3.12),30,[],"jam2"),
((-12,-0.9,1.55),(-12,1.6,1.3),(-12,-1.15,1.5),(-12,1.6,1.3),27,[P(-12,1.6,0)],""),
((-16.6,1.2,1.7),(-18,-3,1.55),(-17.2,0.7,1.65),(-18,-3,1.6),27,[],"layar"),
((-11.3,0.5,1.2),(-12,-0.6,0.52),(-11.6,0.3,1.12),(-12,-0.6,0.52),29,[],"hp"),
((-18,1.35,1.45),(-18,-3,1.15),(-18,0.95,1.4),(-18,-3,1.05),24,[],"ketuk"),
((12.55,-0.5,1.65),(11.4,-14,1.2),(12.55,-0.52,1.65),(11.4,-14,1.2),22,[C(10.72,-13.0)],"beku"),
]
assert len(SH)==42
def ss(x): x=max(0,min(1,x)); return x*x*(3-2*x)
def lerp3(a,b,k): return tuple(a[i]+(b[i]-a[i])*k for i in range(3))
OBJ={}
for o in bpy.data.objects: OBJ.setdefault(o.name.split('.')[0],[]).append(o)
def atur(frame):
    idx=max(i for i,s in enumerate(STARTS) if s<=frame)
    n=max(1,round(DUR[idx]*FPS)); k=(frame-STARTS[idx])/max(1,n-1)
    la,ta,lb,tb,lens,chars,fx=SH[idx]
    B.sembunyi()
    for c in chars:
        # gerak kecil hidup: napas/gemetar, wajah bercerita per shot
        gem=0.008*math.sin(frame*0.55+len(c[0]))
        B.tampil(CAST[c[0]],c[1]+gem,c[2],c[3]+1.5*math.sin(frame*0.11),c[4])
    loc=lerp3(la,lb,ss(k)); tgt=lerp3(ta,tb,ss(k))
    # goyang tangan found footage (beku di shot42)
    amp=0.0 if fx=="beku" else (0.028 if fx in("mundur","koridor") else 0.016)
    loc=(loc[0]+amp*math.sin(frame*0.31),loc[1]+amp*0.6*math.sin(frame*0.23+1.7),loc[2]+amp*0.7*math.sin(frame*0.41+0.6))
    tgt=(tgt[0]+amp*1.6*math.sin(frame*0.27+0.4),tgt[1],tgt[2]+amp*1.2*math.sin(frame*0.37))
    B.kamera(loc,tgt,lens)
    # autofocus berburu sesekali
    cam.data.dof.use_dof=True; cam.data.dof.aperture_fstop=5.6
    cam.data.dof.focus_distance=max(0.3,(Vector(tgt)-Vector(loc)).length*(1+0.06*math.sin(frame*0.19) if idx%5==0 else 1))
    # fx objek
    for o in OBJ.get("sajadah_terangkat",[]):
        ang=ss(k) if fx=="sajadah" else (1 if idx>5 else 0)
        o.rotation_euler.x=rad(-38)*ang; o.location.z=0.02+0.14*ang; o.hide_render=(idx<5)
    for nm in ("bayangan_badan","bayangan_kepala","bayangan_lengan","sajadah_lekuk"):
        for o in OBJ.get(nm,[]): o.hide_render=not(11<=idx<=14)
    if fx=="sujud":
        turun=0.5+0.5*math.sin(k*math.pi*2.2)
        for o in OBJ.get("bayangan_kepala",[]): o.location.z=0.13-0.045*turun
        for o in OBJ.get("bayangan_badan",[]): o.location.z=0.22-0.03*turun
    for o in OBJ.get("tetes",[]):
        o.hide_render=(fx=="hening"); o.scale.z=0.7+0.5*abs(math.sin(frame*0.22+o.location.y))
    for o in OBJ.get("jari_dalam_layar",[])+OBJ.get("telapak_dalam",[]):
        o.hide_render=(fx!="ketuk")
        if fx=="ketuk": o.location.y=-2.92+0.05*abs(math.sin(k*math.pi*2))
    # neon berkedip tidak serempak
    for i in range(5):
        o=bpy.data.objects.get(f"lampu_neon{i}")
        if o: o.data.energy=(65 if i%2==0 else 30)*(0.72 if (frame//7+i)%11==0 else 1.0)
    return idx
def render_frame(frame,out,samples,lebar):
    atur(frame); scene.cycles.samples=samples
    scene.render.resolution_x=lebar; scene.render.resolution_y=int(lebar*16/9)
    scene.render.filepath=out; bpy.ops.render.render(write_still=True)
args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else ['total']
mode=args[0]
if mode=='total': print("TOTAL",TOTAL,"DUR",round(sum(DUR),3),"STARTS",STARTS)
elif mode=='audit':
    rows=[]
    for i,s in enumerate(STARTS):
        for f in (s+2,s+max(3,round(DUR[i]*FPS)-3)):
            idx=atur(f); roots=[CAST[c[0]].root.name for c in SH[idx][5]]
            tem=AAT.audit_shot(roots,kamera=cam,label=f"shot{idx+1:02d}f{f}") if AAT else []
            rows.append((idx+1,f,len(tem),"; ".join(f"{a}:{b}" for a,b in tem)))
            print("AUDIT",idx+1,f,len(tem),tem,flush=True)
    out=args[1] if len(args)>1 else os.path.join(BASE,"audit-animasi.csv")
    with open(out,"w",newline="") as fh: csv.writer(fh).writerows([("shot","frame","temuan","detail")]+rows)
    print("AUDIT_SELESAI",out,"TOTAL_TEMUAN",sum(r[2] for r in rows))
elif mode=='render':
    s,e,out=int(args[1]),int(args[2]),args[3]
    samples=int(args[4]) if len(args)>4 else 14; lebar=int(args[5]) if len(args)>5 else 1080
    os.makedirs(out,exist_ok=True)
    for f in range(s,e+1):
        render_frame(f,os.path.join(out,f"f{f:05d}.png"),samples,lebar); print("FRAME_OK",f,flush=True)
elif mode=='qa':
    out=args[1]; samples=int(args[2]); lebar=int(args[3]); os.makedirs(out,exist_ok=True)
    for f in [int(x) for x in args[4:]]:
        render_frame(f,os.path.join(out,f"qa_{f:05d}.png"),samples,lebar); print("QA_OK",f,flush=True)
