"""Build beverage, score, ring-pull, cold beads and studio. Run with Blender 5.2."""
import bpy as B, os, sys, random, math, time
from math import pi, cos, sin, radians
from mathutils import Vector
from pathlib import Path
C=B.context;D=B.data
ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT))
from take import *
B.ops.wm.read_factory_settings(use_empty=True)
S=C.scene
S.render.engine='CYCLES'
cp=C.preferences.addons['cycles'].preferences
cp.compute_device_type='OPTIX'
cp.get_devices()
for d in cp.devices:d.use=(d.type=='OPTIX')
S.cycles.device='GPU'
S.cycles.samples=int(os.getenv('ZAP_SAMPLES','24'))
S.cycles.use_denoising=True
S.cycles.denoiser='OPTIX'
S.cycles.max_bounces=5;S.cycles.diffuse_bounces=1;S.cycles.glossy_bounces=3;S.cycles.transmission_bounces=4
S.cycles.sample_clamp_indirect=4
S.cycles.use_adaptive_sampling=False
S.cycles.use_light_tree=True
S.cycles.seed=7
S.render.use_persistent_data=True
S.render.fps=60
S.render.film_transparent=True
S.render.image_settings.file_format='PNG';S.render.image_settings.color_mode='RGBA';S.render.image_settings.compression=6
S.view_settings.view_transform='Khronos PBR Neutral';S.view_settings.exposure=-1.39
S.render.resolution_percentage=int(os.getenv('ZAP_PCT','100'))
S.world=D.worlds.new("Soft cool sweep")
S.world.use_nodes=True; world=S.world.node_tree.nodes.get('Background')
world.inputs[0].default_value=(.43,.46,.59,1);world.inputs[1].default_value=.38
S.unit_settings.system='METRIC';S.unit_settings.length_unit='MILLIMETERS'
def collection(name):
    a=D.collections.new(name); S.collection.children.link(a);return a
prod=collection("01  /  ZAP! 01     •     can + lid")
setc=collection("02  /  Strip boxes    •    citrus + ultraviolet")
def obj(name,data,col=prod,parent=None):
    a=D.objects.new(name,data);col.objects.link(a);a.parent=parent;return a
turn=obj('Turntable   ·   Z axis',None)
turn.empty_display_size=.04
def mat(name,c,metal,r,coat=0):
    m=D.materials.new(name);m.use_nodes=True
    p=m.node_tree.nodes.get('Principled BSDF')
    for k,v in [('Base Color',(*c,1)),('Metallic',metal),('Roughness',r),('Coat Weight',coat),('Coat Roughness',.19)]:
        p.inputs[k].default_value=v
    return m,p
alu,p=mat('Al  /  seams',(.65,.68,.71),.96,.204,.13)
lid,p=mat('Brushed  /  end',(.54,.56,.58),.87,.296,.11)
p.inputs['Anisotropic'].default_value=.32
nt=lid.node_tree; no=nt.nodes.new('ShaderNodeTexNoise');no.inputs['Scale'].default_value=319.;no.inputs['Detail'].default_value=2.;no.location=(-570,-190)
bump=nt.nodes.new('ShaderNodeBump');bump.inputs['Strength'].default_value=.16;bump.inputs['Distance'].default_value=.000019;bump.location=(-280,-120)
nt.links.new(no.outputs['Fac'],bump.inputs['Height']);nt.links.new(bump.outputs[0],p.inputs['Normal'])
vio,p=mat('Purple anodised ring',(.185,.011,.83),.6,.233,.37)
dark,p=mat('Score',(.026,.018,.055),.53,.247)
black,p=mat('Depth',(.003,.001,.008),0,.54)
body,p=mat('Citrus  /  satin varnish',(.7,.8,.2),.32,.298,.22)
nt=body.node_tree; printmap=nt.nodes.new('ShaderNodeTexImage');printmap.image=D.images.load(str(ROOT/'art/wrap360.png'));printmap.image.pack()
printmap.location=(-500,240);nt.links.new(printmap.outputs['Color'],p.inputs['Base Color'])
glass,p=mat('Condensation  /  water 1.333',(.975,.995,1),0,.059,.0)
p.inputs['Transmission Weight'].default_value=1.;p.inputs['IOR'].default_value=1.333
def mesh(name,verts,faces,m,smooth=True,parent=turn):
    me=D.meshes.new(name);me.from_pydata([(x/1000,y/1000,z/1000) for x,y,z in verts],[],faces)
    me.update();a=obj(name,me,parent=parent);a.data.materials.append(m)
    if smooth:me.polygons.foreach_set('use_smooth',[True]*len(faces))
    return a
def rev(name,prof,m,uv=False,N=256):
    vs=[];fs=[];uvs=[]
    for j,(r,z) in enumerate(prof):
        for i in range(N+1):
            t=(i/N-.5)*2*pi
            vs.append((sin(t)*r,-cos(t)*r,z));uvs.append((i/N,(z+75)/150))
            k=len(vs)-1
            if i*j:fs.append((k-N-2,k-N-1,k,k-1))
    a=mesh(name,vs,fs,m)
    if uv:
        layer=a.data.uv_layers.new(name='Print')
        for lp in a.data.loops:layer.data[lp.index].uv=uvs[lp.vertex_index]
    return a
def bevel(o,amt,n=3):
    b=o.modifiers.new('Pressed edge','BEVEL');b.width=amt*.001;b.segments=n;b.harden_normals=True
    o.modifiers.new('Panel normals','WEIGHTED_NORMAL')
can=rev("Label   ·   cold foil",[(24.6,-72.7),(24.94,-72.62),(25.5,-72.1),(26,-71.34),(26.95,-70.35),(27.8,-69.15),(28.53,-68.06),(28.93,-66.8),(29,-65.6),(29,58.7),(28.94,60),(28.79,61),(28.35,62.3),(27.48,64.06),(26.5,65.6),(25.45,67.62),(24.94,69),(24.78,70.1),(24.77,73.45)],body,True,384)
rev("Base   ·   recessed",[(.001,-68.1),(8,-68.2),(14,-68.85),(18,-70.03),(20,-71.6),(21.92,-74.65),(22.55,-75.20),(23.14,-75.38),(23.94,-75.38),(24.46,-75.25),(24.8,-74.82),(24.98,-74.19),(25.2,-72.6),(25.45,-72.06),(25.47,-72.0)],alu)
rev("Seam   ·   rolled aluminium",[(24.61,71.58),(24.98,71.64),(25.6,71.92),(25.92,72.1),(26.04,72.45),(26.01,73.05),(26.08,73.9),(26.12,74.42),(26.04,74.87),(25.78,75.27),(25.44,75.48),(24.94,75.55),(24.45,75.44),(24.04,75.1),(23.84,74.56),(23.81,73.2),(23.53,70),(23.1,69.83),(22.85,69.98),(22.5,71.6),(22.24,72.4),(21.86,72.74),(21.5,72.78),(21.45,72.4)],alu)
rev("U-channel",[(22,72.37),(21.89,72.68),(21.64,72.81),(21.43,72.82),(21.12,72.74),(20.85,72.55),(20.55,72.5),(20.17,72.58),(20.,72.73),(19.47,72.77),(19.2,72.67),(19.03,72.6)],lid)
def cylinder(n,x,y,z,r1,r2,h,m,N=96,par=turn):
    vs=[(r1*cos(i*2*pi/N),r2*sin(i*2*pi/N),zz) for zz in [-h*.5,h*.5] for i in range(N)]
    fs=[tuple(reversed(range(N))),tuple(range(N,N*2))]+[(i,(i+1)%N,N+(i+1)%N,N+i) for i in range(N)]
    a=mesh(n,vs,fs,m,False,par);a.location=(x*.001,y*.001,z*.001);return a
def cut(a,b):
    mod=a.modifiers.new('Stamp','BOOLEAN');mod.operation='DIFFERENCE';mod.object=b
    C.view_layer.objects.active=a;B.ops.object.modifier_apply(modifier=mod.name)
    D.objects.remove(b,do_unlink=True)
top=cylinder('End panel',0,0,72.34,19.40,19.40,.66,lid,192)
cut(top,cylinder('Die',0,-10.26,72.34,10.23,7.9,3,lid))
bevel(top,.12)
cylinder('Inner shadow',0,0,64,24.5,24.5,1.,black)
def groove(n,pts,r,m,par=turn,loop=True):
    c=D.curves.new(n,'CURVE');c.dimensions='3D'; c.bevel_depth=r*.001;c.bevel_resolution=2
    p=c.splines.new('POLY');p.points.add(len(pts)-1)
    for v,(x,y,z) in zip(p.points,pts):v.co=(x*.001,y*.001,z*.001,1.)
    p.use_cyclic_u=loop
    a=obj(n,c,parent=par);c.materials.append(m);return a
def oval(cx,cy,z,rx,ry):return [(cx+rx*cos(i*pi/64),cy+ry*sin(i*pi/64),z) for i in range(128)]
groove('Break score',oval(0,-10.26,72.52,10.21,7.88),.103,dark)
groove('Break highlight',oval(0,-10.26,72.659,10.55,8.18),.121,alu)
hinge=obj('Scored panel pivot',None,parent=turn);hinge.location=(0,-.0025,.0725);hinge.empty_display_size=.004
floor=cylinder('Scored panel',0,-7.76,-.09,10.055,7.72,.47,lid,96,hinge);bevel(floor,.178)
groove('Recess',oval(0,-7.78,.12,8.06,5.85),.19,lid,hinge)
groove('Panel crease',[(16.9*cos(radians(i)),16.9*sin(radians(i)),72.55) for i in range(-17,198)],.32,alu,loop=False)
for sign in [1,-1]:
    groove('Side stamp',[(sign*(10.9+1.4*cos(i*pi/96)),3+5*sin(i*pi/96),72.59) for i in range(192)],.26,lid)
tab=obj('Pull hinge',None,parent=turn);tab.location=(0,-.0029,.07324);tab.empty_display_size=.006
pts=[(0,-6.32),(2.6,-6.2),(4.6,-5.86),(5.42,-5.16),(5.78,-3.7),(5.77,-1.28),(5.61,1.2),(6.43,4.63),(6.84,7.75),(6.59,11.48),(5.6,13.93),(4.1,15.12),(2,15.72),(0,15.84)]
pts+= [(-x,y) for x,y in reversed(pts[1:-1])]
n=len(pts);vs=[(x,y,z) for z in [-.41,.41] for x,y in pts];fs=[tuple(reversed(range(n))),tuple(range(n,2*n))]+[(i,(i+1)%n,(i+1)%n+n,i+n) for i in range(n)]
ring=mesh('Ring pull   ·   anodised violet',vs,fs,vio,False,tab)
for y,rx,ry in [(8.69,4.56,4.77),(-.27,3.45,3.26)]:
    cut(ring,cylinder('Punch',0,y,0,rx,ry,4,alu,64,tab))
    groove('Folded lip',oval(0,y,.36,rx+.24,ry+.24),.253,vio,tab)
bevel(ring,.265,4)
groove('Pull bead',[(x*.932,(y-4)*.958+4,.36) for x,y in pts],.253,vio,tab)
nose=cylinder('Bridge',0,-1.09,73.09,3.,3.46,.5,vio,96,turn);bevel(nose,.21)
pin=rev('Rivet',[(.01,72.48),(2.24,72.64),(2.29,73.49),(2.22,73.72),(1.93,73.87),(.01,73.97)],alu,N=96)
pin.location.y=-.0006
groove('Rivet ridge',oval(0,-.6,73.895,1.72,1.72),.08,lid)

# Spherical caps with a small gravity-directed drift, planted in clusters on lacquer and lid.
def drops():
    g=random.Random(1001)
    vs=[];fs=[];done=[]
    for i in range(4010):
        top=i>3750
        if top:
            x=g.uniform(-18,18);y=g.uniform(-18,18)
            if x*x+y*y>18**2 or abs(x)<7.4 and y>-8 or (x/10.8)**2+((y+10.26)/8.6)**2<1:continue
            ctr=Vector((x,y,72.67));nor=Vector((0,0,1));along=Vector((1,0,0));up=Vector((0,1,0))
            r=g.uniform(.06,.51)
        else:
            a=g.uniform(-pi,pi);z=g.uniform(-66,59)
            if i>480 and i%3==0:
                a,z=g.choice(done);a+=g.gauss(0,.051);z+=g.gauss(0,1.79)
            nor=Vector((sin(a),-cos(a),0.));ctr=nor*29.+Vector((0,0,z));along=Vector((cos(a),sin(a),0));up=Vector((0,0,1))
            r=.09+g.random()**3.7*.51
            if i<314:r+=g.uniform(.12,.66)
            if i<71:r+=.45
            if i<160:done.append((a,z))
            if abs(a)<.8 and z>0:r*=.92
        if r<.13:continue
        height=g.uniform(1.,1.19)+(.29 if r>.85 else 0)
        depth=g.uniform(.67,.94)
        N=14 if r>.59 else 8
        L=7 if r>.59 else 4
        for j in range(L+1):
            el=-.28+(pi/2+.279)*j/L
            for k in range(N):
                ang=2*pi*k/N
                u=sin(ang)*cos(el);v=cos(ang)*cos(el)
                p=ctr+along*(r*v*(1-u*.086))+up*(r*u*height)+nor*(r*(sin(el)*depth-.075-.054*u))
                vs.append(tuple(p))
                if j>0:
                    e=len(vs)-1;en=e+1 if k<N-1 else e-N+1
                    fs.append((e-N,en-N,en,e))
    a=mesh('Cold beads   ·   variable contact angle',vs,fs,glass);a.visible_shadow=False
drops()
def look(a,target=(0.,0.,0.)):
    a.rotation_euler=(Vector(target)-a.location).to_track_quat('-Z','Y').to_euler()
def soft(n,v,w,h,energy,color=(1.,1.,1.),aim=(0.,0.,0.)):
    l=D.lights.new(n,'AREA');l.shape='RECTANGLE';l.size=w;l.size_y=h;l.energy=energy;l.color=color
    a=obj(n,l,setc);a.location=v;look(a,aim);return a
# Fit the 21st lighting recipe, keep the broad box off the logo. Add strips for the metal bevels.
# Use the built-in strip lights in the portable edition.
key=soft('Key | silk',(-.186,-.144,.135),.086,.32,1.63,(1.,.963,.913))
fill=soft('Front | unprinted white',(-.044,-.25,.045),.184,.286,.92)
fill.data.specular_factor=.18
soft('Skim | UV',(.149,.124,.04),.027,.27,.42,(.51,.44,1.))
soft('Silver line',(.152,.007,.031),.012,.23,.085)
soft('Strip | tangerine',(-.126,.062,-.015),.03,.29,.56,(1.,.49,.17))
soft('Top left lid',(-.074,.041,.216),.085,.145,.44)
soft('Under | silver bounce',(.03,-.012,-.207),.18,.06,.47)
ca=D.cameras.new('Portrait gate');cam=obj('Product Orbit',ca,setc);S.camera=cam
ca.sensor_fit='HORIZONTAL';ca.sensor_width=36;ca.clip_start=.005
def setshot(shot,f,k=False):
    ang,spin,aim,w,sx,sy,pull=pose(shot,f/60)
    ang=radians(ang)
    turn.rotation_euler.z=radians(spin)
    tab.rotation_euler.x=radians(pull)
    tab.location.y=-.0006-.00282*(1-cos(radians(pull)));tab.location.z=.07324+.00282*sin(radians(pull))
    hinge.rotation_euler.x=radians(90*(1 if shot in ("pop","spiral","serve") else clamp((pull-8)/30)))
    tgt=(0,0,aim/1000);dist=.353 if shot not in ('click','macro','flash') else .275
    cam.location=(0,-dist*cos(ang),aim/1000+dist*sin(ang))
    look(cam,tgt)
    ca.lens=36*dist*1000/w
    S.render.resolution_x=sx;S.render.resolution_y=sy
    if k:
        for a,prop in ((turn,'rotation_euler'),(tab,'rotation_euler'),(tab,'location'),(hinge,'rotation_euler'),(cam,'location'),(cam,'rotation_euler'),(ca,'lens')):
            a.keyframe_insert(prop,frame=f+1)
def render(scene,f,test=False):
    setshot(scene,f)
    p=ROOT/('check' if test else 'plates')/('%s%03d.png'%(scene,f))
    if not test and p.exists():return
    S.render.filepath=str(p)
    st=time.time()
    B.ops.render.render(write_still=True)
    print('FRAME',p.name,'%.3f seconds'%(time.time()-st),flush=True)
if __name__=='__main__':
    args=sys.argv[sys.argv.index('--')+1:]
    if args[0]=='proof':
        for arg in args[1:]:
            name,num=arg.split(':');render(name,int(num),True)
    elif args[0] in ('render','adapt'):
        rates={'zero':(100,24),'click':(100,16),'pop':(82,12),'trio':(82,12),'flash':(100,16),'final':(84,15),'turn':(100,14),'spiral':(100,14),'serve':(100,14)}
        for name in args[1:] or counts:
            if args[0]=='adapt':S.render.resolution_percentage,S.cycles.samples=rates.get(name,(100,24))
            for f in range(counts[name]):render(name,f)
    elif args[0]=='save':
        S.frame_start=1;S.frame_end=121
        for f in range(121):setshot('open',f,True)
        S.frame_set(95);S.render.resolution_percentage=100
        S.render.filepath='//check/turntable_'
        S.cycles.samples=48
        B.ops.wm.save_as_mainfile(filepath=str(ROOT/'ZAP! 01.blend'))

