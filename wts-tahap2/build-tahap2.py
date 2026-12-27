# Warung Terakhir untuk Sinta — Tahap 2 stills (30 shot, 2-4 mnt)
# Rutinitas sore: Raka hafal nasi telur separuh dibungkus, kedekatan
# kecil (kursi pojok Ibu), warung makin sepi. Ekspresif (aturan pengguna
# 26 Des): ekspresi jelas tiap shot, beat sedih mata berkaca + air mata
# tetes di pipi (bagian karakter, nempel tulang head), menangis tangan
# ke mata. Bersambung dari akhir
# Tahap 1 (Sinta janji besok sore). Bungkus nasi/payung HANYA di dialog
# (belum ada kode Claude) — tidak ditampilkan.
# Karakter ASLI Dunia Warung: chibi_dialog Claude (Raka hijau-putih +
# celemek kain, Sinta kuning) di warteg paten Claude. Koreksi pengguna
# 26 Des 21:28: BUKAN karakter Sei Rotan. Nol objek baru buatan sendiri.
# Mode: stills (bawaan) | anim START END OUTDIR [SAMPLES] | audit
#   anim/audit membaca timeline.json di samping file ini (30 baris,
#   shot i = baris i, 24fps; format sama timeline Ep5). Timeline saat
#   ini PLACEHOLDER pra-VO (len/13.1+0.22) — ganti dengan timeline VO
#   asli sebelum render penuh, lalu isi TOTAL workflow = ceil(total*24).
#   Kamera zoom dramatis perlahan tiap shot: mulai ditarik mundur
#   8% + lensa 0,94x, berakhir persis framing still yang disetujui
#   (dolly+lensa naik halus smootherstep), hard cut antar shot.
#   Pembicara dialog mulut bergerak (talk Claude) + bob kepala/dada/
#   gestur halus; narasi Raka mulut nyaris tertutup; lawan reaksi
#   kepala (angguk/menoleh); kedip berkala. Air mata meluncur di beat
#   sedih/menangis (EMOSI), tangan mengusap saat menangis (shot 15
#   Sinta, 27 Raka). Posisi kontinu dalam shot (rig diam, CONSTANT),
#   akhir shot 30 = pose still kasir, bersambung tahap 3.
#   audit: audit anti-tembus pada frame kunci (tengah ucapan) tiap
#   shot, hasil CSV+TXT di WTS_OUT/qa-anim (modul audit lokal saja,
#   tidak ikut staging GitHub).
# Env: WTS_OUT, WTS_ONLY (mis. 1,2,3), WTS_ENGINE=CYCLES|EEVEE,
#      WTS_SAMPLES, WTS_AUDIT_DIR
import bpy, json, math, os, random, sys, time
random.seed(31)
from mathutils import Vector
HERE = os.path.dirname(os.path.abspath(__file__))
def cari(nama, *dirs):
    for d in dirs:
        p = os.path.join(d, nama)
        if os.path.exists(p): return p
    raise FileNotFoundError(nama)
INT_SRC = cari('set_interior_chibi.py', HERE, os.path.join(HERE,'..','..','dunia','claude'))
CHAR_SRC = cari('chibi_dialog.py', HERE, os.path.join(HERE,'..','..','gabung'))
KAIN_SRC = cari('warung_bon_semua_kain.py', HERE, os.path.join(HERE,'..','..','dunia','claude'))
OUT = os.environ.get('WTS_OUT') or os.path.join(HERE,'stills')
os.makedirs(OUT, exist_ok=True)
ONLY = set(int(x) for x in os.environ.get('WTS_ONLY','').split(',') if x.strip())

ig = {"__name__":"claude_interior","__file__":INT_SRC}; exec(compile(open(INT_SRC).read(), INT_SRC, "exec"), ig)
bpy.ops.wm.read_factory_settings(use_empty=True)
wcoll, wcams = ig["build_set"]("warteg", clear=True, dummy=False, prefix="W_")
for o in wcoll.objects:
    if o.type=='FONT' and 'BAHARI' in o.data.body:
        o.data.body = o.data.body.replace('WARTEG BAHARI','WARUNG RAKA')
sc = bpy.context.scene
# sore hari: cahaya hangat keemasan dari arah pintu, warung tetap terang
world = bpy.data.worlds.new("W_sore"); world.use_nodes=True
bg = world.node_tree.nodes["Background"]
bg.inputs["Color"].default_value=(0.55,0.30,0.13,1); bg.inputs["Strength"].default_value=0.70
sc.world = world
def light(name, loc, energy, color, target=(0,0,0.7), size=2.0):
    d=bpy.data.lights.new(name,'AREA'); d.energy=energy; d.color=color; d.size=size
    o=bpy.data.objects.new(name,d); o.location=loc; sc.collection.objects.link(o)
    o.rotation_euler=(Vector(target)-Vector(loc)).to_track_quat('-Z','Y').to_euler(); return o
light('lampu_warung',(0,-2.5,2.6),125,(1,0.74,0.44),target=(-0.4,0.4,0.6),size=3)
light('lampu_wajah',(-0.4,-4.5,1.6),60,(1,0.80,0.55),target=(-0.4,0,0.8),size=2)
light('cahaya_sore_pintu',(2.6,-2.2,2.0),85,(1,0.62,0.30),target=(0,0.4,0.7),size=2.5)

# ---------- karakter chibi asli Dunia Warung (sama Ep1-Ep5) ----------
code = open(CHAR_SRC).read()
code = code.replace('for z in (0.70, 0.82, 0.94, 1.06):', 'for z in ():')
code = code.split("\ndef main():")[0]
g = {"__name__":"claude_char"}; exec(compile(code, CHAR_SRC, "exec"), g)
make_character, arms, pose_arm, mx = g["make_character"], g["arms"], g["pose_arm"], g["mx"]
talk = g["talk"]
key_bone, key_shape = g["key_bone"], g["key_shape"]
kg = {"__name__":"claude_kain"}; exec(compile(open(KAIN_SRC).read(), KAIN_SRC, "exec"), kg)
def all_fcurves(action):
    if action is None: return []
    if hasattr(action,"fcurves"): return list(action.fcurves)
    out=[]
    for layer in getattr(action,"layers",[]):
        for strip in getattr(layer,"strips",[]):
            for bag in getattr(strip,"channelbags",[]) or []: out.extend(list(bag.fcurves))
    return out
_PROF=[(0.56,0.285),(0.66,0.295),(0.80,0.265),(0.94,0.245),(1.04,0.200),(1.12,0.130),(1.18,0.060)]
def _selubung(z_natif):
    Z=2.0*z_natif
    if Z<=_PROF[0][0]: rx=0.24
    elif Z>=_PROF[-1][0]: rx=_PROF[-1][1]
    else: rx=next(r0+(r1-r0)*(Z-z0)/(z1-z0) for (z0,r0),(z1,r1) in zip(_PROF,_PROF[1:]) if z0<=Z<=z1)
    return rx/2-0.016, rx*0.82/2+0.004
def pasang_celemek(ch, nama, warna, warna_saku):
    kg["KAIN"]["celemek"].update(warna=warna, pola="polos")
    kg["KAIN"]["saku"].update(warna=warna_saku, pola="polos")
    dummy=kg["buat_armature"](nama+"_dummy")
    bagian=kg["buat_celemek"](nama, dummy, None, selubung=_selubung)
    bpy.data.objects.remove(dummy, do_unlink=True)
    rig=ch["rig"]
    for ob in bagian:
        for md in list(ob.modifiers):
            if md.type=='ARMATURE': ob.modifiers.remove(md)
        ob.vertex_groups.clear()
        for v in ob.data.vertices: v.co=(v.co.x*2, v.co.y*2, v.co.z*2)
        if ob.data.shape_keys:
            for kb in ob.data.shape_keys.key_blocks:
                for pt in kb.data: pt.co=(pt.co.x*2, pt.co.y*2, pt.co.z*2)
            ad=ob.data.shape_keys.animation_data
            if ad and ad.action:
                for fc in all_fcurves(ad.action):
                    if not any(m.type=='CYCLES' for m in fc.modifiers): fc.modifiers.new('CYCLES')
        for slot in ob.material_slots:
            if slot.material and slot.material.name in ("WB_Kain_celemek","WB_Kain_saku"):
                slot.material.name=slot.material.name+"_"+nama
        kg["pasang_ke_karakter"](ob, rig, peta_tulang={"pinggang":"hips","dada":"chest"}, tulang=["pinggang","dada"])
        ob.parent=rig
    return bagian
raka = make_character("raka", female=False)
sinta = make_character("sinta", female=True)
def recolor(mname, rgb):
    m=bpy.data.materials.get(mname)
    if m and m.use_nodes:
        for n in m.node_tree.nodes:
            if n.type=='RGB': n.outputs[0].default_value=g["lin"](tuple(int(c*255) for c in rgb))
            if n.type=='BSDF_PRINCIPLED': n.inputs["Base Color"].default_value=g["lin"](tuple(int(c*255) for c in rgb))
            if n.type=='MIX' and len(n.inputs)>6: n.inputs[6].default_value=g["lin"](tuple(int(c*255) for c in rgb))
recolor("raka_celana",(0.10,0.10,0.12))
recolor("sinta_blus",(0.95,0.72,0.12))
_badan=next(o for o in raka["rig"].children_recursive if o.type=="MESH" and any(sl.material and sl.material.name=="raka_kaos" for sl in o.material_slots))
kg["cetak_teks_kain"](bpy.data.materials["raka_kaos"], _badan, teks="Qennan", warna="#FFFFFF")
pasang_celemek(raka, "celemek_raka", "#3E6FA3", "#2F5985")
for ch in (raka,sinta): ch["rig"].scale=(0.5,0.5,0.5)
# ---------- ekspresi: alis + air mata meluncur (aturan pengguna) ----------
# Geometri tetes PERSIS still yang disetujui; muncul/hilang via shape
# key "AirMata" (Basis tersembunyi di dalam kepala), tetes meluncur
# turun via shape key "Meluncur" (pola tahap 1). Alis paten diberi
# shape key "AlisSedih" (ujung dalam naik) + "AlisNaik" (kaget) tanpa
# mengubah file paten. Air mata = bagian karakter (face_pt Claude,
# attach tulang head), bukan objek dunia baru.
face_pt, ellipsoid, attach = g["face_pt"], g["ellipsoid"], g["attach"]
def _shape_sembunyi(ob, pusat, geser=Vector((0,0,0))):
    asli=[v.co.copy() for v in ob.data.vertices]
    ob.shape_key_add(name="Basis",from_mix=False)
    for i,co in enumerate(asli):
        ob.data.shape_keys.key_blocks["Basis"].data[i].co = \
            pusat+(co-pusat)*0.15+Vector((0,0.10,0))
        ob.data.vertices[i].co = pusat+(co-pusat)*0.15+Vector((0,0.10,0))
    k=ob.shape_key_add(name="AirMata",from_mix=False)
    for i,co in enumerate(asli): k.data[i].co=co
    k2=ob.shape_key_add(name="Meluncur",from_mix=False)
    for i in range(len(asli)):
        # delta relatif Basis: AirMata=1 + Meluncur=1 = asli+geser
        k2.data[i].co=ob.data.shape_keys.key_blocks["Basis"].data[i].co+geser
    return ob
def buat_air_mata(ch, nama):
    # kilau di bawah mata + dua tetes memanjang di pipi, per mata
    # (koordinat sama persis still tahap 2 yang disetujui)
    mat=g["material"](nama+"_airmata",(165,212,248),0.08,0.35)
    drops=[]
    for sd in (-1,1):
        for j,(x,z,r) in enumerate(((0.225,-0.075,(0.062,0.018,0.017)),
                        (0.235,-0.165,(0.029,0.023,0.062)),
                        (0.250,-0.275,(0.023,0.019,0.044)))):
            c=face_pt(sd*x,z,0.018)
            ob=ellipsoid(nama+"_airmata", c, r, mat)
            attach(ob, ch["rig"], "head")
            geser=(Vector((sd*0.008,0.015,-0.020)) if j==0 else
                   Vector((sd*0.015,0.025,-0.070)))
            drops.append(_shape_sembunyi(ob,c,geser=geser))
    ch["airmata"]=drops
def buat_alis_ekspresi(ch):
    alis=[o for o in ch["head_parts"] if o.name.startswith("alis")]
    for ob in alis:
        asli=[v.co.copy() for v in ob.data.vertices]
        ob.shape_key_add(name="Basis",from_mix=False)
        sedih=ob.shape_key_add(name="AlisSedih",from_mix=False)
        naik=ob.shape_key_add(name="AlisNaik",from_mix=False)
        for i,co in enumerate(asli):
            w=max(0.0,min(1.0,(0.34-abs(co.x))/0.23))  # ujung dalam
            sedih.data[i].co=co+Vector((0,0,0.055*w))
            naik.data[i].co=co+Vector((0,0,0.045))
    return alis
buat_air_mata(raka,"raka"); buat_air_mata(sinta,"sinta")
raka["alis"]=buat_alis_ekspresi(raka); sinta["alis"]=buat_alis_ekspresi(sinta)
# beat air mata meluncur: shot -> {karakter: level 0..1}
# sedih berkaca+tetes: Sinta 14/21/30, Raka 17/22/24;
# menangis + tangan mengusap: Sinta 15, Raka 27
EMOSI={14:{"sinta":0.85},15:{"sinta":1.0},21:{"sinta":0.85},
       30:{"sinta":0.85},17:{"raka":0.85},22:{"raka":0.85},
       24:{"raka":0.85},27:{"raka":1.0}}

def taruh(ch, x, y, rot_deg, z=0.0):
    ch["rig"].location=(x,y,z); ch["rig"].rotation_euler=(0,0,math.radians(rot_deg))
MULUT={'senyum':0.38,'bicara':0.62,'kaget':0.78,'sedih':0.05,
       'menangis':0.32,'netral':0.12}
MATA={'senyum':0.14,'bicara':0.0,'kaget':0.0,'sedih':0.22,
      'menangis':0.30,'netral':0.05}
KEPALA={'senyum':-2,'bicara':0,'kaget':-5,'sedih':5,
        'menangis':7,'netral':2}
def gestur(ch, expr, tangan=0, frame=1, bob=0.0, mouth=True):
    # ekspresi jelas: mulut (tanpa gigi) + mata (Kedip parsial) + kepala.
    # bob: angkat pergelangan gestur (satuan lokal) untuk bob halus
    # pembicara; tangan 4/5 bob = geser usapan menyamping di pipi.
    # mouth=False bila mulut dianimasikan terpisah (talk/narasi).
    if mouth:
        key_shape(ch["mouth"], "MulutBuka", frame, MULUT[expr])
    key_shape(ch["eyes"], "Kedip", frame, MATA[expr])
    key_bone(ch["rig"], "head", frame, pitch=KEPALA[expr])
    if tangan==1:  # sama arms "bicara" Claude, pergelangan bisa bob
        pose_arm(ch["rig"], 1, Vector((0.45,-0.42,0.96+bob)), Vector((0.3,-0.8,0.4)), frame)
        pose_arm(ch["rig"], -1, Vector((-0.50,-0.10,0.70)), Vector((-0.35,-0.2,-1)), frame)
    elif tangan==2:
        for sd in (-1,1): pose_arm(ch["rig"], sd, mx(Vector((0.34,-0.52,0.92+bob)),sd), mx(Vector((0.25,-0.55,-0.35)),sd), frame)
    elif tangan==3:
        pose_arm(ch["rig"], 1, Vector((0.18,-0.42,1.05+bob)), Vector((-0.4,-0.6,0.3)), frame)
        pose_arm(ch["rig"], -1, mx(Vector((0.50,-0.10,0.70)),-1), mx(Vector((0.35,-0.2,-1)),-1), frame)
    elif tangan in (4,5):
        # menangis: tangan naik mengusap air mata di pipi (lengan pendek +
        # kepala besar: pergelangan di samping rahang, jari naik ke pipi;
        # 4=tangan kiri/+X, 5=tangan kanan/-X sesuai sisi kamera);
        # bob menggeser pergelangan menyamping = gerakan mengusap
        sd = 1 if tangan==4 else -1
        pose_arm(ch["rig"], sd, mx(Vector((0.45+bob,-0.42,1.35-bob*0.4)),sd),
                 mx(Vector((-0.6-bob,-0.2,0.75)),sd), frame)
        pose_arm(ch["rig"], -sd, mx(Vector((0.50,-0.10,0.70)),-sd),
                 mx(Vector((0.35,-0.2,-1)),-sd), frame)
    else: arms(ch,frame,"diam")

# shot: (kamera_pos, kamera_target, lensa, setup)
# setup: (raka_pos_rot_pose_expr_tangan, sinta_...) pose: b=berdiri d=duduk j=jalan x=sembunyi
# FRAMING SINETRON: establishing 1x, lalu close-up emosi shot-counter-shot,
# zoom dramatis makin rapat (lensa 50 -> 65 -> 80) di beat penting.
WIDE=((-0.15,-4.6,1.65),(-0.15,0.45,0.75),40)
# Raka di samping etalase (-0.05,0.55) hadap kamera/Sinta; Sinta depan etalase
CU_R=((-0.35,-1.85,1.18),(-0.72,0.55,0.92),52)      # close-up Raka
ECU_R=((-0.52,-1.55,1.14),(-0.72,0.55,0.95),58)     # zoom dramatis Raka
CU_S=((-0.55,-1.85,1.16),(-0.05,0.45,0.92),52)      # close-up Sinta
ECU_S=((-0.48,-1.55,1.12),(-0.05,0.45,0.95),58)     # zoom dramatis Sinta
OTS_R=((0.15,-1.55,1.22),(-0.65,0.60,0.90),48)      # over-shoulder ke Raka
OTS_S=((-0.85,-1.45,1.22),(-0.10,0.45,0.90),48)      # counter-shot ke Sinta
CU_S_DUDUK=((-1.55,-1.85,1.12),(-0.98,0.08,0.90),52)
CU_R_MEJA=((-1.15,-2.05,1.18),(-0.32,-0.12,0.92),52)
PINTU_CU=((0.45,-1.65,1.18),(1.05,0.75,0.92),52)
KURSI=((-0.55,-2.15,1.12),(-0.85,0.25,0.65),48)
ECU_RM=((-0.95,-1.80,1.14),(-0.32,-0.12,0.95),58)
ECU_SD=((-1.55,-1.60,1.12),(-0.98,0.08,0.92),58)
CU_RK=((0.10,-1.55,1.18),(0.46,0.68,0.92),52)
CU_SK=((0.55,-1.75,1.16),(0.98,0.12,0.92),52)
ECU_RK=((0.15,-1.25,1.14),(0.46,0.68,0.95),58)
ECU_SK=((0.62,-1.45,1.12),(0.98,0.12,0.95),58)
# posisi digeser hasil audit anti-tembus frame kunci (26 Des, pola
# tahap 1): Raka kasir keluar dari etalase (57-82mm), Raka meja
# menjauh dari kepala Sinta duduk, Sinta duduk mundur dari meja,
# Sinta kasir menjauh dari galon; target kamera terkait ikut geser
R_ETALASE=(-0.72,0.60,55,'b'); R_MEJA=(-0.30,-0.16,55,'b'); R_KASIR=(0.44,0.66,35,'b')
R_KURSI=(-0.65,0.35,35,'b')
S_PINTU=(1.05,0.75,35,'b'); S_DUDUK=(-1.03,0.10,-65,'d'); S_KASIR=(0.97,0.08,-45,'b')
S_DEPAN=(-0.05,0.45,-55,'b'); S_X=(1.05,0.75,35,'x')
SHOTS=[
 (WIDE,R_ETALASE,S_PINTU,'senyum','senyum',1,1),
 (PINTU_CU,R_ETALASE,S_PINTU,'senyum','bicara',0,1),
 (OTS_R,R_ETALASE,S_DEPAN,'bicara','senyum',2,0),
 (CU_R,R_ETALASE,S_DEPAN,'bicara','senyum',2,0),
 (ECU_S,R_ETALASE,S_DEPAN,'senyum','kaget',0,2),
 (OTS_R,R_ETALASE,S_DEPAN,'bicara','senyum',1,0),
 (OTS_S,R_ETALASE,S_DEPAN,'senyum','bicara',0,1),
 (ECU_R,R_ETALASE,S_DEPAN,'bicara','senyum',1,0),
 (WIDE,R_MEJA,S_DUDUK,'senyum','senyum',1,0),
 (CU_S_DUDUK,R_MEJA,S_DUDUK,'senyum','bicara',0,1),
 (CU_R_MEJA,R_MEJA,S_DUDUK,'bicara','senyum',2,0),
 (ECU_SD,R_MEJA,S_DUDUK,'senyum','bicara',0,2),
 (ECU_RM,R_MEJA,S_DUDUK,'bicara','sedih',1,0),
 (CU_S_DUDUK,R_MEJA,S_DUDUK,'senyum','sedih',0,1),
 (ECU_SD,R_MEJA,S_DUDUK,'netral','menangis',0,4),
 (CU_S_DUDUK,R_MEJA,S_DUDUK,'senyum','bicara',0,1),
 (KURSI,R_KURSI,S_X,'sedih','netral',1,0),
 (CU_S_DUDUK,R_MEJA,S_DUDUK,'senyum','bicara',0,1),
 (ECU_RM,R_MEJA,S_DUDUK,'bicara','senyum',1,0),
 (ECU_SD,R_MEJA,S_DUDUK,'senyum','senyum',0,0),
 (CU_S_DUDUK,R_MEJA,S_DUDUK,'netral','sedih',0,1),
 (CU_R_MEJA,R_MEJA,S_DUDUK,'sedih','sedih',1,0),
 (ECU_SD,R_MEJA,S_DUDUK,'sedih','bicara',0,1),
 (ECU_RM,R_MEJA,S_DUDUK,'sedih','sedih',1,0),
 (CU_S_DUDUK,R_MEJA,S_DUDUK,'senyum','bicara',0,3),
 (CU_R_MEJA,R_MEJA,S_DUDUK,'bicara','senyum',2,0),
 (ECU_RM,R_MEJA,S_DUDUK,'menangis','senyum',5,0),
 (CU_SK,R_KASIR,S_KASIR,'senyum','bicara',0,1),
 (CU_RK,R_KASIR,S_KASIR,'bicara','senyum',2,0),
 (ECU_SK,R_KASIR,S_KASIR,'senyum','sedih',0,1),
]
cam_data=bpy.data.cameras.new("CAM_WTS"); cam=bpy.data.objects.new("CAM_WTS",cam_data)
cam_data.clip_end=200  # sensor bawaan = framing still yang disetujui
sc.collection.objects.link(cam); sc.camera=cam
ENGINE=os.environ.get('WTS_ENGINE','EEVEE').upper()
if ENGINE=='CYCLES':
    sc.render.engine='CYCLES'; sc.cycles.device='CPU'; sc.cycles.use_denoising=True
else:
    for engine in ("BLENDER_EEVEE_NEXT","BLENDER_EEVEE"):
        try: sc.render.engine=engine; break
        except TypeError: pass
    if hasattr(sc.eevee,"use_raytracing"): sc.eevee.use_raytracing=False
sc.render.resolution_x, sc.render.resolution_y = 720,1280
sc.render.resolution_percentage=100; sc.render.fps=24
sc.view_settings.view_transform='Standard'
def set_samples(n):
    if ENGINE=='CYCLES': sc.cycles.samples=n
    else:
        try: sc.eevee.taa_render_samples=n
        except Exception: pass

def pasang(ch, spec, expr, tangan, frame=1, mouth=True):
    x,y,rot,pose = spec
    hide = pose=='x'
    for o in [ch["rig"]]+list(ch["rig"].children_recursive): o.hide_render=hide
    taruh(ch,x,y,rot,z=0.04 if pose=='d' else 0.0)  # audit: celana x bangku
    ch["rig"].keyframe_insert('location',frame=frame)
    ch["rig"].keyframe_insert('rotation_euler',frame=frame)
    if hide: return
    if pose=='d':
        # duduk di bangku warteg (permukaan ~0,30): rig z 0,04, paha maju,
        # betis turun, kaki menapak lantai (pose_duduk Ep2)
        for sd,n in ((1,".L"),(-1,".R")):
            key_bone(ch["rig"],"thigh"+n,frame,pitch=-78,roll=sd*10)
            key_bone(ch["rig"],"shin"+n,frame,pitch=66)
            key_bone(ch["rig"],"foot"+n,frame,pitch=-18)
        for b in ("hips","chest","head"): key_bone(ch["rig"],b,frame)
    else:
        for b in ("thigh.L","thigh.R","shin.L","shin.R","foot.L","foot.R","hips","chest","head"):
            key_bone(ch["rig"],b,frame)
    gestur(ch,expr,tangan,frame=frame,mouth=mouth)

ARGS=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else ['stills']
MODE=ARGS[0] if ARGS else 'stills'
CHARS={'raka':raka,'sinta':sinta}
FPS=24

def muat_timeline():
    p=cari('timeline.json',HERE)
    tl=json.load(open(p))
    assert len(tl['lines'])==30 and len(SHOTS)==30, "timeline/shot harus 30"
    for i,L in enumerate(tl['lines'],1): assert L['i']==i, f"baris {i} tidak urut"
    if tl.get('placeholder'):
        print("PERINGATAN timeline.json PLACEHOLDER pra-VO — jangan render penuh",flush=True)
    return tl

def bangun_anim(tl):
    """Keyframe seluruh timeline. Return (FRAMES, segmen) dengan
    segmen[i]=(frame_awal_shot, frame_akhir_shot, frame_ucap_awal,
    frame_ucap_akhir). Shot menempati jeda sesudah baris sebelumnya
    (cut tepat sesudah ucapan sebelumnya selesai, zoom jalan terus
    selama jeda); frame 1..FRAMES tertutup penuh tanpa celah."""
    total=tl['total']; FRAMES=math.ceil(total*FPS)
    segmen={}
    for L in tl['lines']:
        i=L['i']
        sa=max(1,int(L['start']*FPS)); sb=min(FRAMES,int(L['end']*FPS))
        awal=1 if i==1 else segmen[i-1][1]+1
        akhir=FRAMES if i==30 else sb
        segmen[i]=(awal,akhir,sa,sb)
    for L in tl['lines']:
        i,sp=L['i'],L['sp']
        (campos,target,lensa),rs,ss,re_,se_,rt,st=SHOTS[i-1]
        awal,akhir,sa,sb=segmen[i]
        speaker='raka' if sp=='raka_narasi' else sp
        spec={'raka':(rs,re_,rt),'sinta':(ss,se_,st)}
        for ci,(nama,ch) in enumerate(CHARS.items()):
            s_,expr,tangan=spec[nama]
            # pose dasar di kedua ujung shot: posisi kontinu, kembali
            # persis pose still di akhir shot (shot 30 bersambung tahap 3)
            pasang(ch,s_,expr,tangan,frame=awal,mouth=False)
            pasang(ch,s_,expr,tangan,frame=akhir,mouth=False)
            if s_[3]=='x': continue
            v0=MULUT[expr]; base_pitch=KEPALA[expr]
            if nama==speaker and sp!='raka_narasi':
                key_shape(ch["mouth"],"MulutBuka",awal,v0)
                key_shape(ch["mouth"],"MulutBuka",sa,0.0)
                talk(ch,sa+2,max(sa+3,sb-2))
                key_shape(ch["mouth"],"MulutBuka",min(akhir,sb+4),v0)
                key_shape(ch["mouth"],"MulutBuka",akhir,v0)
            elif nama==speaker:  # narasi batin: mulut nyaris tertutup
                key_shape(ch["mouth"],"MulutBuka",awal,min(v0*0.5,0.16))
                key_shape(ch["mouth"],"MulutBuka",akhir,min(v0*0.5,0.16))
            else:  # lawan: ekspresi dasar, berubah tipis di tengah
                tengah=v0 if expr in ('sedih','menangis') else (
                    min(0.5,v0+0.05) if v0 else 0.0)
                key_shape(ch["mouth"],"MulutBuka",awal,v0)
                key_shape(ch["mouth"],"MulutBuka",(awal+akhir)//2,tengah)
                key_shape(ch["mouth"],"MulutBuka",akhir,v0)
            # air mata meluncur di beat emosional: sedih = kilau+tetes
            # pertama per mata, menangis = semua tetes (sama still)
            level=EMOSI.get(i,{}).get(nama,0.0)
            for j,ob in enumerate(ch["airmata"]):
                tampil=level if (expr=='menangis' or
                                 (expr=='sedih' and j%3<2)) else 0.0
                key_shape([ob],"AirMata",awal,0.0)
                key_shape([ob],"AirMata",min(akhir,sa+16),tampil)
                key_shape([ob],"AirMata",akhir,tampil)
                key_shape([ob],"Meluncur",awal,0.0)
                key_shape([ob],"Meluncur",min(akhir,sa+16),0.0)
                key_shape([ob],"Meluncur",max(awal,sb-4),1.0 if tampil else 0.0)
                key_shape([ob],"Meluncur",akhir,1.0 if tampil else 0.0)
            alis_sedih=max(level,0.7 if expr in ('sedih','menangis') else 0.0)
            for ob in ch["alis"]:
                key_shape([ob],"AlisSedih",awal,0.0)
                key_shape([ob],"AlisSedih",min(akhir,sa+16),alis_sedih)
                key_shape([ob],"AlisSedih",akhir,alis_sedih)
                key_shape([ob],"AlisNaik",awal,1.0 if expr=='kaget' else 0.0)
                key_shape([ob],"AlisNaik",akhir,1.0 if expr=='kaget' else 0.0)
            # gestur: pembicara bob, lawan bob tipis, menangis mengusap
            if tangan in (4,5):
                for k,f in enumerate(range(sa+2,sb-2,8)):
                    gestur(ch,expr,tangan,frame=f,
                           bob=0.07 if k%2==0 else -0.07,mouth=False)
            elif tangan and (nama==speaker or tangan==2):
                amp=(0.06 if sp!='raka_narasi' else 0.03)*(0.5 if level else 1.0)
                for k,f in enumerate(range(sa+4,sb-4,12)):
                    gestur(ch,expr,tangan,frame=f,
                           bob=amp if k%2==0 else -amp*0.4,mouth=False)
            elif tangan in (1,3):  # lawan tetap hidup, bob pelan
                for k,f in enumerate(range(sa+8,sb-4,16)):
                    gestur(ch,expr,tangan,frame=f,
                           bob=0.025 if k%2==0 else -0.01,mouth=False)
            # kepala/dada: pembicara bob mengikuti ucapan, lawan
            # reaksi angguk + menoleh ke pembicara lalu kembali,
            # narasi gerakan pelan (mulut tertutup)
            lain='sinta' if nama=='raka' else 'raka'
            arah=1 if spec[lain][0][0]>s_[0] else -1
            if nama==speaker and sp!='raka_narasi':
                for k,f in enumerate(range(sa+4,sb-4,12)):
                    key_bone(ch["rig"],"head",f,yaw=arah*(4 if k%2==0 else 1),
                             pitch=base_pitch+(3 if k%2==0 else -1))
                    key_bone(ch["rig"],"chest",f,pitch=2 if k%2==0 else 0)
            elif nama==speaker:  # narasi
                key_bone(ch["rig"],"head",min(akhir,sa+14),
                         yaw=arah*3,pitch=base_pitch+2)
                key_bone(ch["rig"],"chest",min(akhir,sa+14),pitch=1)
            else:
                angguk=2 if expr=='menangis' else 4
                key_bone(ch["rig"],"head",min(akhir,sa+8),yaw=arah*8,
                         pitch=base_pitch+angguk,roll=arah*3)
                key_bone(ch["rig"],"head",max(awal,(sa+sb)//2),yaw=arah*6,
                         pitch=base_pitch)
                key_bone(ch["rig"],"chest",min(akhir,sa+8),pitch=2)
            if level:  # menunduk pelan saat mata berkaca/menangis
                key_bone(ch["rig"],"head",min(akhir,sa+18),yaw=arah*4,
                         pitch=max(base_pitch+2,7))
                key_bone(ch["rig"],"chest",min(akhir,sa+18),pitch=3)
            # kedip berkala, kembali ke bukaan mata ekspresi dasar
            for f in range(60+ci*41,FRAMES,173):
                if awal+8<=f<=akhir-8:
                    for df,v in ((-3,MATA[expr]),(0,1),(1,1),(4,MATA[expr])):
                        key_shape(ch["eyes"],"Kedip",f+df,v)
        # kamera zoom dramatis perlahan: mulai mundur 8% dari target
        # + lensa 0,94x, berakhir persis framing still (smootherstep)
        tgt=Vector(target); pos=Vector(campos)
        pos_awal=tgt+(pos-tgt)*1.08
        for fr in (0.0,0.25,0.5,0.75,1.0):
            e=fr*fr*fr*(fr*(fr*6-15)+10)
            f=awal+round((akhir-awal)*fr)
            p=pos_awal.lerp(pos,e)
            cam.location=p; cam_data.lens=lensa*(0.94+0.06*e)
            cam.rotation_euler=(tgt-p).to_track_quat('-Z','Y').to_euler()
            cam.keyframe_insert('location',frame=f)
            cam.keyframe_insert('rotation_euler',frame=f)
            cam_data.keyframe_insert('lens',frame=f)
    # interpolasi: rig CONSTANT (hard cut, tanpa meluncur antar shot),
    # sisanya LINEAR (tanpa overshoot bezier ke perabot)
    for ch in CHARS.values():
        ad=ch["rig"].animation_data
        if ad and ad.action:
            for fc in all_fcurves(ad.action):
                for kp in fc.keyframe_points:
                    kp.interpolation=('CONSTANT' if fc.data_path in
                                      ('location','rotation_euler') else 'LINEAR')
        for bagian in (ch["mouth"],ch["eyes"],ch["airmata"],ch["alis"]):
            for o in bagian:
                ad=o.data.shape_keys.animation_data if o.data.shape_keys else None
                if ad and ad.action:
                    for fc in all_fcurves(ad.action):
                        for kp in fc.keyframe_points: kp.interpolation='LINEAR'
    for fc in all_fcurves(cam.animation_data.action)+all_fcurves(cam_data.animation_data.action):
        for kp in fc.keyframe_points: kp.interpolation='LINEAR'
    sc.frame_start,sc.frame_end=1,FRAMES
    print(f"WTS frames={FRAMES} total={total}s engine={ENGINE} "
          f"objek={len(bpy.data.objects)}",flush=True)
    return FRAMES,segmen

def shot_di_frame(segmen,f):
    for i,(awal,akhir,sa,sb) in segmen.items():
        if awal<=f<=akhir: return i
    return 30 if f>segmen[30][1] else 1

def set_sembunyi(i):
    # Sinta sembunyi shot 17 (pose x); celemek anak rig Raka ikut rig
    for nama,ch in CHARS.items():
        spec=SHOTS[i-1][1] if nama=='raka' else SHOTS[i-1][2]
        hide=spec[3]=='x'
        for o in [ch["rig"]]+list(ch["rig"].children_recursive):
            o.hide_render=hide

if MODE=='stills':
    set_samples(int(os.environ.get('WTS_SAMPLES','4')))
    for i,((campos,target,lensa),rs,ss,re_,se_,rt,st) in enumerate(SHOTS,1):
        if ONLY and i not in ONLY: continue
        pasang(raka,rs,re_,rt); pasang(sinta,ss,se_,st)
        for nama,ch,expr in (("raka",raka,re_),("sinta",sinta,se_)):
            # air mata persis still disetujui: sedih kilau+tetes pertama,
            # menangis semua tetes, Meluncur 0 (posisi asli)
            for j,ob in enumerate(ch["airmata"]):
                ob.data.shape_keys.key_blocks["AirMata"].value=(
                    1.0 if (expr=='menangis' or
                            (expr=='sedih' and j%3<2)) else 0.0)
                ob.data.shape_keys.key_blocks["Meluncur"].value=0.0
            level=EMOSI.get(i,{}).get(nama,0.0)
            alis_sedih=max(level,0.7 if expr in ('sedih','menangis') else 0.0)
            for ob in ch["alis"]:
                ob.data.shape_keys.key_blocks["AlisSedih"].value=alis_sedih
                ob.data.shape_keys.key_blocks["AlisNaik"].value=(
                    1.0 if expr=='kaget' else 0.0)
        cam.location=campos; cam_data.lens=lensa
        cam.rotation_euler=(Vector(target)-Vector(campos)).to_track_quat('-Z','Y').to_euler()
        sc.render.filepath=os.path.join(OUT,f"shot-{i:02d}.png")
        bpy.ops.render.render(write_still=True)
        print(f"SHOT {i:02d} selesai", flush=True)
    print("TAHAP2 STILLS DONE", OUT)
elif MODE=='anim':
    s,e,outdir=int(ARGS[1]),int(ARGS[2]),ARGS[3]
    set_samples(int(ARGS[4]) if len(ARGS)>4 else int(os.environ.get('WTS_SAMPLES','8')))
    tl=muat_timeline(); FRAMES,segmen=bangun_anim(tl)
    for o in bpy.data.objects:  # pola Ep5: bevel off saat anim (cepat)
        for m in o.modifiers:
            if m.type=="BEVEL": m.show_render=False
    os.makedirs(outdir,exist_ok=True)
    sc.render.image_settings.file_format='PNG'
    for f in range(s,e+1):
        set_sembunyi(shot_di_frame(segmen,f))
        sc.frame_set(f)
        sc.render.filepath=os.path.join(outdir,f"f{f:05d}.png")
        t0=time.time(); bpy.ops.render.render(write_still=True)
        print(f"RENDERED f{f:05d} shot{shot_di_frame(segmen,f):02d} "
              f"{time.time()-t0:.1f}s",flush=True)
    print(f"TAHAP2 ANIM DONE {s}-{e} -> {outdir}",flush=True)
elif MODE=='audit':
    tl=muat_timeline(); FRAMES,segmen=bangun_anim(tl)
    audit_dir=os.environ.get('WTS_AUDIT_DIR') or os.path.expanduser(
        '~/workspace/audit-anti-tembus')
    if audit_dir not in sys.path: sys.path.insert(0,audit_dir)
    import audit_anti_tembus as AAT
    qa=os.path.join(OUT,'qa-anim'); os.makedirs(qa,exist_ok=True)
    semua=[]
    for L in tl['lines']:
        i=L['i']; awal,akhir,sa,sb=segmen[i]
        f=(sa+sb)//2  # frame kunci: tengah ucapan, gestur/bob aktif
        set_sembunyi(i); sc.frame_set(f)
        tampil=[n for n in CHARS
                if (SHOTS[i-1][1] if n=='raka' else SHOTS[i-1][2])[3]!='x']
        duduk={n for n in tampil
               if (SHOTS[i-1][1] if n=='raka' else SHOTS[i-1][2])[3]=='d'}
        temuan=AAT.audit_shot(karakter=tampil,kamera=cam,duduk=duduk,
                              label=f"shot{i:02d} f{f}")
        semua += [(i,f,who,msg) for who,msg in temuan]
    import csv
    with open(os.path.join(qa,'audit-tahap2.csv'),'w',newline='') as fh:
        w=csv.writer(fh); w.writerow(['shot','frame','subjek','masalah'])
        w.writerows(semua)
    with open(os.path.join(qa,'audit-tahap2.txt'),'w') as fh:
        fh.write(f"Audit anti-tembus Tahap 2, frame kunci tengah ucapan "
                 f"30 shot, timeline placeholder={bool(tl.get('placeholder'))}\n"
                 f"Total temuan: {len(semua)}\n")
        for i,f,who,msg in semua: fh.write(f"shot{i:02d} f{f} {who}: {msg}\n")
    print(f"TAHAP2 AUDIT DONE temuan={len(semua)} -> {qa}",flush=True)
else:
    raise SystemExit(f"mode tidak dikenal: {MODE} (stills|anim|audit)")
