import bpy, math, sys
from mathutils import Vector, Matrix
bpy.ops.wm.read_factory_settings(use_empty=True)
sc=bpy.context.scene
A=sys.argv[sys.argv.index("--")+1:] if "--" in sys.argv else []
SAMPLES=int(A[0]) if A else 160; RESX=int(A[1]) if len(A)>1 else 1600
OUT=A[2] if len(A)>2 else "/tmp/motor2.png"

def mat(n,c,r=0.35,metal=0.0,coat=0.0,bump=0.0,bs=90):
    m=bpy.data.materials.new(n);m.use_nodes=True;b=m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value=(*c,1);b.inputs["Roughness"].default_value=r
    b.inputs["Metallic"].default_value=metal
    if coat:b.inputs["Coat Weight"].default_value=coat;b.inputs["Coat Roughness"].default_value=0.05
    if bump:
        nt=m.node_tree;tc=nt.nodes.new("ShaderNodeTexCoord");no=nt.nodes.new("ShaderNodeTexNoise")
        no.inputs["Scale"].default_value=bs;no.inputs["Detail"].default_value=4
        bp=nt.nodes.new("ShaderNodeBump");bp.inputs["Strength"].default_value=bump;bp.inputs["Distance"].default_value=0.0015
        nt.links.new(tc.outputs["Object"],no.inputs["Vector"]);nt.links.new(no.outputs["Fac"],bp.inputs["Height"]);nt.links.new(bp.outputs["Normal"],b.inputs["Normal"])
    return m
WHITE=mat("Putih",(0.80,0.80,0.82),0.22,coat=0.7)
RED=mat("Merah",(0.17,0.001,0.002),0.22,coat=0.5)
BLACK=mat("PlastikHitam",(0.002,0.002,0.0025),0.62,bump=0.3)
DARK=mat("Gelap",(0.010,0.010,0.011),0.5,bump=0.2)
TIRE=mat("Ban",(0.003,0.003,0.003),0.96,bump=0.35,bs=160)
LEATHER=mat("Jok",(0.002,0.002,0.0025),0.86,bump=0.5,bs=150)
CHROME=mat("Krom",(0.9,0.92,0.95),0.07,metal=1)
STEEL=mat("Baja",(0.55,0.57,0.6),0.3,metal=1)
RIM=mat("Velg",(0.012,0.012,0.014),0.28,metal=0.6,coat=0.6)
GLASS=mat("Lensa",(0.16,0.20,0.26),0.08,coat=1)
REFLECT=mat("Reflektor",(0.35,0.38,0.42),0.18,metal=1)
AMBER=mat("Sein",(0.55,0.16,0.004),0.15,coat=1)
TAIL=mat("LampuBlkg",(0.5,0.008,0.012),0.14,coat=1)
MIRROR=mat("Spion",(0.95,0.97,1),0.02,metal=1)
DECALB=mat("StripHitam",(0.01,0.01,0.012),0.3,coat=0.7)
TEXTW=mat("TeksPutih",(0.95,0.95,0.95),0.35)

def fin(ob,m=None,smooth=True):
    if m and hasattr(ob.data,"materials"):ob.data.materials.append(m)
    if smooth and hasattr(ob.data,"polygons"):
        for p in ob.data.polygons:p.use_smooth=True
    return ob

def profile(name,pts,thick,m,yoff=0.0,bevel=0.02):
    """Side-profile polygon (x,z) extruded across Y."""
    n=len(pts);verts=[]
    for s in (-1,1):
        for x,z in pts:verts.append((x,yoff+s*thick/2,z))
    faces=[tuple(range(n-1,-1,-1)),tuple(range(n,2*n))]
    for i in range(n):
        j=(i+1)%n;faces.append((i,j,j+n,i+n))
    me=bpy.data.meshes.new(name);me.from_pydata(verts,[],faces);me.update()
    ob=bpy.data.objects.new(name,me);sc.collection.objects.link(ob)
    if bevel>0:
        mod=ob.modifiers.new("bev","BEVEL");mod.width=bevel;mod.segments=3;mod.limit_method='ANGLE'
    return fin(ob,m)

def box(name,loc,size,m,rot=(0,0,0),bevel=0.01):
    bpy.ops.mesh.primitive_cube_add(location=loc,rotation=rot)
    ob=bpy.context.object;ob.name=name;ob.dimensions=size;bpy.ops.object.transform_apply(scale=True)
    if bevel>0:
        mod=ob.modifiers.new("bev","BEVEL");mod.width=min(bevel,min(size)/2.1);mod.segments=3
    return fin(ob,m)

def cyl_between(name,p1,p2,r,m,r2=None,verts=24):
    p1,p2=Vector(p1),Vector(p2);d=p2-p1
    bpy.ops.mesh.primitive_cone_add(vertices=verts,radius1=r,radius2=r if r2 is None else r2,depth=d.length,location=(p1+p2)/2)
    ob=bpy.context.object;ob.name=name
    ob.rotation_mode='QUATERNION';ob.rotation_quaternion=Vector((0,0,1)).rotation_difference(d.normalized())
    return fin(ob,m)

def sphere(name,loc,scale,m,rot=(0,0,0)):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=32,ring_count=20,location=loc,rotation=rot)
    ob=bpy.context.object;ob.name=name;ob.scale=scale;bpy.ops.object.transform_apply(scale=True)
    return fin(ob,m)

def torus(name,loc,major,minor,m,rot=(math.pi/2,0,0),scale=(1,1,1)):
    bpy.ops.mesh.primitive_torus_add(major_segments=64,minor_segments=20,major_radius=major,minor_radius=minor,location=loc,rotation=rot)
    ob=bpy.context.object;ob.name=name;ob.scale=scale;bpy.ops.object.transform_apply(scale=True)
    return fin(ob,m)

def arc_strip(name,cx,cz,r,a0,a1,width,m,taper_front=False,thick=0.012):
    steps=28;verts=[];faces=[]
    for i in range(steps+1):
        t=i/steps;a=math.radians(a0+(a1-a0)*t)
        w=width/2
        if taper_front:w*= (0.35+0.65*min(1,t*3)) if a0<a1 else 1
        x,z=cx+r*math.cos(a),cz+r*math.sin(a)
        verts += [(x,-w,z),(x,w,z)]
    for i in range(steps):
        faces.append((2*i,2*i+1,2*i+3,2*i+2))
    me=bpy.data.meshes.new(name);me.from_pydata(verts,[],faces);me.update()
    ob=bpy.data.objects.new(name,me);sc.collection.objects.link(ob)
    sol=ob.modifiers.new("sol","SOLIDIFY");sol.thickness=thick
    bev=ob.modifiers.new("bev","BEVEL");bev.width=0.006;bev.segments=2
    return fin(ob,m)

def tube(name,pts,r,m):
    cu=bpy.data.curves.new(name,'CURVE');cu.dimensions='3D';cu.bevel_depth=r;cu.bevel_resolution=4
    sp=cu.splines.new('BEZIER');sp.bezier_points.add(len(pts)-1)
    for bp,p in zip(sp.bezier_points,pts):
        bp.co=p;bp.handle_left_type='AUTO';bp.handle_right_type='AUTO'
    ob=bpy.data.objects.new(name,cu);sc.collection.objects.link(ob);return fin(ob,m,False)

def text_obj(name,body,loc,size,m,slant=0.0):
    cu=bpy.data.curves.new(name,'FONT');cu.body=body;cu.size=size;cu.extrude=0.0015
    cu.align_x='CENTER';cu.align_y='CENTER';cu.shear=0.35
    ob=bpy.data.objects.new(name,cu);sc.collection.objects.link(ob)
    # local X = slanted along body, local Y = up-ish, normal = -Y (right side)
    xdir=Vector((math.cos(slant),0,math.sin(slant)));zdir=Vector((0,-1,0));ydir=zdir.cross(xdir)
    M=Matrix.Identity(4)
    for i,v in enumerate((xdir,ydir,zdir)):
        for j in range(3):M[j][i]=v[j]
    M.translation=Vector(loc);ob.matrix_world=M
    return fin(ob,m,False)

# ---------- wheels ----------
def wheel(cx,front):
    torus("Ban",(cx,0,0.28),0.238,0.042,TIRE,scale=(1,0.95,1))
    torus("VelgRing",(cx,0,0.28),0.168,0.020,RIM,scale=(1,0.8,1))
    cyl_between("Hub",(cx,-0.045,0.28),(cx,0.045,0.28),0.038,RIM)
    for i in range(5):
        a=math.radians(i*72+18)
        dx,dz=math.cos(a),math.sin(a)
        box("Palang",(cx+dx*0.098,0,0.28+dz*0.098),(0.165,0.028,0.034),RIM,rot=(0,-a,0),bevel=0.008)
    # tread blocks, chevron alternating
    for i in range(44):
        a=2*math.pi*i/44
        for s in (-1,1):
            x,z=cx+0.277*math.cos(a),0.28+0.277*math.sin(a)
            box("AlurBan",(x,s*0.030,z),(0.040,0.052,0.014),TIRE,
                rot=(s*0.45,-a+math.pi/2,0),bevel=0.003)
    if front:
        cyl_between("Cakram",(cx,-0.062,0.28),(cx,-0.052,0.28),0.088,STEEL,verts=40)
        for i in range(12):
            a=2*math.pi*i/12
            cyl_between("LubangCakram",(cx+0.068*math.cos(a),-0.066,0.28+0.068*math.sin(a)),
                        (cx+0.068*math.cos(a),-0.060,0.28+0.068*math.sin(a)),0.007,BLACK,verts=10)
        box("Kaliper",(cx-0.075,-0.062,0.345),(0.055,0.035,0.085),DARK,rot=(0,0.5,0),bevel=0.008)
wheel(0.63,True);wheel(-0.63,False)

# forks + steering
for s in (-1,1):
    cyl_between("ForkBawah",(0.63,s*0.072,0.28),(0.505,s*0.072,0.68),0.026,BLACK)
    cyl_between("ForkKrom",(0.505,s*0.072,0.68),(0.455,s*0.072,0.90),0.017,CHROME)
cyl_between("KolomSetir",(0.46,0,0.80),(0.36,0,1.00),0.035,BLACK)

# ---------- body panels (side profiles) ----------
# rear white body, sharp diagonal
profile("BodiBelakang",[(-0.905,0.745),(-0.70,0.76),(-0.38,0.715),(-0.08,0.655),(0.02,0.54),
    (-0.05,0.45),(-0.32,0.42),(-0.64,0.47),(-0.85,0.60),(-0.91,0.675)],0.24,WHITE,bevel=0.024)
# stepped seat rising to rear
profile("Jok",[(-0.89,0.83),(-0.62,0.865),(-0.36,0.835),(-0.25,0.79),(0.02,0.765),
    (0.13,0.71),(0.115,0.65),(-0.02,0.63),(-0.35,0.675),(-0.74,0.735),(-0.89,0.77)],0.24,LEATHER,bevel=0.032)
# centre tunnel / inner leg shield
profile("TamengDalam",[(0.285,0.80),(0.375,0.715),(0.405,0.42),(0.365,0.275),
    (0.275,0.275),(0.26,0.56)],0.205,BLACK,bevel=0.025)
profile("BodiBawahJok",[(-0.20,0.655),(-0.045,0.64),(-0.03,0.42),(-0.06,0.29),
    (-0.22,0.29),(-0.24,0.52)],0.225,BLACK,bevel=0.025)
# lower side skirts + floorboard
profile("SkirtBawah",[(-0.42,0.335),(0.30,0.325),(0.40,0.22),(0.28,0.135),(-0.38,0.145),
    (-0.52,0.245)],0.27,BLACK,bevel=0.025)
box("LantaiKaki",(0.06,0,0.26),(0.60,0.35,0.045),BLACK,bevel=0.018)
for i in range(6):
    box("AlurLantai",(-0.10+i*0.075,0,0.285),(0.028,0.315,0.008),DARK,bevel=0.003)
# front cowl: slanted wedge sweeping back
profile("TamengDepan",[(0.30,0.945),(0.45,0.92),(0.565,0.765),(0.625,0.59),(0.585,0.46),
    (0.455,0.40),(0.365,0.52),(0.30,0.77)],0.235,WHITE,bevel=0.022)
# centre nose ridge
profile("HidungTameng",[(0.465,0.91),(0.58,0.75),(0.63,0.59),(0.585,0.49),(0.54,0.62),
    (0.50,0.79)],0.08,WHITE,bevel=0.016)
# triangular swept headlights both sides
for s in (-1,1):
    profile("RumahLampu",[(0.365,0.755),(0.505,0.825),(0.62,0.735),(0.61,0.655),
        (0.475,0.64),(0.385,0.695)],0.020,BLACK,yoff=s*0.118,bevel=0.008)
    profile("LampuDepan",[(0.38,0.755),(0.50,0.81),(0.605,0.73),(0.595,0.67),
        (0.48,0.66),(0.40,0.70)],0.022,REFLECT,yoff=s*0.126,bevel=0.008)
    profile("LensaLampu",[(0.395,0.755),(0.495,0.80),(0.59,0.725),(0.58,0.68),
        (0.485,0.675),(0.415,0.705)],0.010,GLASS,yoff=s*0.140,bevel=0.005)
    # red/black cowl decal wedge
    profile("StripTamengMerah",[(0.40,0.575),(0.565,0.505),(0.53,0.43),(0.42,0.445),
        (0.395,0.51)],0.008,RED,yoff=s*0.122,bevel=0.003)
    profile("StripTamengHitam",[(0.44,0.545),(0.545,0.50),(0.525,0.455),(0.455,0.475)],0.008,DECALB,yoff=s*0.128,bevel=0.003)
    sphere("SeinDepan",(0.50,s*0.126,0.555),(0.035,0.016,0.020),AMBER)
# number plate
box("PlatDepan",(0.525,0,0.875),(0.02,0.19,0.055),BLACK,rot=(0,-0.35,0),bevel=0.005)
text_obj("TeksHondaPlat","HONDA",(0.50,-0.0,0.878),0.032,TEXTW,slant=0)
# rotate plate text to face front (+X): rebuild matrix
ob=bpy.data.objects["TeksHondaPlat"]
xdir=Vector((0,1,0));zdir=Vector((0.94,0,0.34)).normalized();ydir=zdir.cross(xdir)
M=Matrix.Identity(4)
for i,v in enumerate((xdir,ydir,zdir)):
    for j in range(3):M[j][i]=v[j]
M.translation=Vector((0.537,0,0.878));ob.matrix_world=M

# handlebar cover, angular red
profile("CoverStang",[(0.26,1.005),(0.42,1.045),(0.525,0.985),(0.50,0.915),(0.34,0.895),
    (0.255,0.945)],0.22,RED,bevel=0.02)
box("VisorSpeedo",(0.345,0,1.035),(0.13,0.17,0.025),BLACK,rot=(0,0.45,0),bevel=0.01)
# handlebar + grips + levers
cyl_between("Stang",(0.335,-0.27,1.005),(0.335,0.27,1.005),0.014,STEEL)
for s in (-1,1):
    cyl_between("Grip",(0.335,s*0.20,1.005),(0.335,s*0.295,1.005),0.021,BLACK)
    cyl_between("TuasRem",(0.37,s*0.19,0.995),(0.45,s*0.26,0.975),0.006,STEEL)
    cyl_between("TangkaiSpion",(0.34,s*0.17,1.02),(0.30,s*0.255,1.165),0.007,BLACK)
    sphere("Spion",(0.295,s*0.29,1.20),(0.015,0.085,0.040),BLACK,rot=(0,0,s*0.12))
    sphere("KacaSpion",(0.283,s*0.29,1.20),(0.008,0.076,0.033),MIRROR,rot=(0,0,s*0.12))

# fenders
arc_strip("SpakborDepan",0.63,0.28,0.318,22,132,0.145,RED,taper_front=True,thick=0.014)
arc_strip("SpakborBelakang",-0.63,0.28,0.315,55,175,0.17,BLACK,thick=0.012)
profile("EkorPlat",[(-0.86,0.66),(-0.97,0.60),(-0.98,0.42),(-0.90,0.40),(-0.845,0.55)],0.13,BLACK,bevel=0.015)
box("PlatBelakang",(-0.965,0,0.50),(0.015,0.17,0.13),BLACK,rot=(0,0.12,0),bevel=0.005)
profile("LampuBelakang",[(-0.915,0.76),(-0.86,0.735),(-0.855,0.685),(-0.905,0.675)],0.15,TAIL,bevel=0.012)
# grab rail
tube("Behel",[(-0.64,-0.10,0.83),(-0.85,-0.095,0.855),(-0.95,0,0.845),(-0.85,0.095,0.855),(-0.64,0.10,0.83)],0.016,BLACK)

# engine, CVT, swingarm, shock, exhaust
box("Mesin",(-0.18,0,0.27),(0.42,0.24,0.26),DARK,bevel=0.05)
profile("CoverCVT",[(-0.62,0.36),(-0.30,0.40),(-0.08,0.34),(-0.10,0.22),(-0.40,0.18),(-0.62,0.24)],0.07,BLACK,yoff=0.135,bevel=0.025)
box("Swingarm",(-0.45,-0.105,0.29),(0.42,0.045,0.09),DARK,rot=(0,0.03,0),bevel=0.015)
cyl_between("Shock",(-0.58,0.10,0.34),(-0.50,0.10,0.66),0.026,BLACK)
cyl_between("PerShock",(-0.565,0.10,0.42),(-0.525,0.10,0.60),0.036,DARK)
# exhaust: pipe + big muffler angled up, right side
tube("LeherKnalpot",[(0.02,-0.06,0.20),(-0.18,-0.13,0.20),(-0.34,-0.155,0.27)],0.024,DARK)
cyl_between("Knalpot",(-0.30,-0.16,0.28),(-0.84,-0.17,0.435),0.068,BLACK,r2=0.058,verts=32)
cyl_between("UjungKnalpot",(-0.84,-0.175,0.43),(-0.875,-0.175,0.44),0.052,DARK,r2=0.046,verts=32)
cyl_between("LubangKnalpot",(-0.872,-0.175,0.44),(-0.885,-0.175,0.442),0.026,BLACK,verts=24)
box("HeatShield",(-0.58,-0.205,0.362),(0.36,0.012,0.058),BLACK,rot=(0,-0.27,0),bevel=0.016)
# side stand (left) + centre stand hint
cyl_between("StandarSamping",(-0.05,0.14,0.22),(-0.16,0.30,0.005),0.013,BLACK)
box("KakiStandar",(-0.17,0.31,0.008),(0.07,0.05,0.012),BLACK,bevel=0.004)

# side decals: diagonal red + black stripes + Beat text (both sides)
for s in (-1,1):
    profile("StripMerah",[(-0.865,0.735),(-0.60,0.70),(-0.20,0.545),(-0.16,0.50),
        (-0.52,0.615),(-0.85,0.66)],0.008,RED,yoff=s*0.124,bevel=0.003)
    profile("StripHitam",[(-0.845,0.645),(-0.55,0.60),(-0.24,0.475),(-0.30,0.44),
        (-0.62,0.53),(-0.83,0.585)],0.008,DECALB,yoff=s*0.124,bevel=0.003)
text_obj("TeksBeat","Beat",(-0.575,-0.133,0.645),0.09,TEXTW,slant=-0.30)
text_obj("TeksHondaSamping","HONDA",(0.44,-0.130,0.575),0.026,DECALB,slant=-0.12)

# ---------- studio ----------
world=bpy.data.worlds.new("W");sc.world=world;world.use_nodes=True
world.node_tree.nodes["Background"].inputs[0].default_value=(1,1,1,1)
world.node_tree.nodes["Background"].inputs[1].default_value=1.35
bpy.ops.mesh.primitive_plane_add(size=30,location=(0,0,0))
g=bpy.context.object;g.name="Lantai";fm=mat("LantaiPutih",(0.98,0.98,0.98),0.95);fb=fm.node_tree.nodes["Principled BSDF"];fb.inputs["Emission Color"].default_value=(1,1,1,1);fb.inputs["Emission Strength"].default_value=0.55;fin(g,fm,False)
def area(name,loc,energy,size,look=(0,0,0.5)):
    ld=bpy.data.lights.new(name,'AREA');ld.energy=energy;ld.shape='RECTANGLE';ld.size=size;ld.size_y=size*0.6
    ob=bpy.data.objects.new(name,ld);sc.collection.objects.link(ob);ob.location=loc
    ob.rotation_mode='QUATERNION'
    ob.rotation_quaternion=(Vector(look)-Vector(loc)).to_track_quat('-Z','Y')
area("Key",(2.2,-2.4,3.2),800,2.5)
area("Fill",(-2.6,-1.8,2.0),350,2.5)
area("Rim",(-1.5,2.6,2.6),700,2.0)
area("Top",(0.3,0.4,3.6),260,3.0)
# softbox reflection cards (not seen by camera)
for i,(loc,rot) in enumerate([((1.8,-2.2,1.6),(1.1,0,0.7)),((-2.2,-1.2,1.4),(1.2,0,-0.9)),((0,0,3.2),(0,0,0))]):
    bpy.ops.mesh.primitive_plane_add(size=2.4,location=loc,rotation=rot)
    ob=bpy.context.object;ob.name=f"Softbox{i}"
    m=bpy.data.materials.new(f"SB{i}");m.use_nodes=True
    em=m.node_tree.nodes.new("ShaderNodeEmission");em.inputs["Strength"].default_value=1.4
    m.node_tree.links.new(em.outputs[0],m.node_tree.nodes["Material Output"].inputs[0])
    ob.data.materials.append(m);ob.visible_camera=False

cam=bpy.data.cameras.new("Cam");cam.lens=68
co=bpy.data.objects.new("Cam",cam);sc.collection.objects.link(co);sc.camera=co
co.location=(2.95,-3.35,1.32)
co.rotation_mode='QUATERNION'
co.rotation_quaternion=(Vector((-0.02,0,0.52))-co.location).to_track_quat('-Z','Y')

sc.render.engine='CYCLES';sc.cycles.samples=SAMPLES;sc.cycles.use_denoising=True
sc.render.resolution_x=RESX;sc.render.resolution_y=int(RESX*0.75)
sc.render.filepath=OUT;sc.render.image_settings.file_format='PNG'
sc.view_settings.view_transform='Standard';sc.view_settings.look='None';sc.view_settings.exposure=-0.5
bpy.ops.wm.save_as_mainfile(filepath="/tmp/motor-beat-realistis2.blend")
bpy.ops.render.render(write_still=True)
print("DONE",OUT)
