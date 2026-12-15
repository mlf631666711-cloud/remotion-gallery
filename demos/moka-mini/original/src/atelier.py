# MOKA-MINI  /  The little morning workshop
# Run from project folder with Blender 5.2 --background --factory-startup --python src/atelier.py
import sys, math, random, time, bpy
from math import sin,cos,pi,atan2,sqrt,exp,acos,radians as rad
from mathutils import Vector
from pathlib import Path
from math import tau as T
ROOT=Path(__file__).resolve().parent.parent
A=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
S=bpy.context.scene; R=S.render
bpy.ops.wm.read_factory_settings(use_empty=True)
S=bpy.context.scene; R=S.render
S.name='MOKA-MINI | Coffee for one'
R.engine='CYCLES'
cp=bpy.context.preferences.addons['cycles'].preferences
cp.compute_device_type='OPTIX'
for d in cp.get_devices_for_type('OPTIX'):
    d.use=d.type=='OPTIX'
C=S.cycles
C.device='GPU'
C.use_denoising=True
C.denoiser='OPENIMAGEDENOISE'
try:C.denoising_use_gpu=True;C.denoising_quality='BALANCED'
except:pass
C.denoising_input_passes='RGB_ALBEDO_NORMAL'
C.max_bounces=4;C.diffuse_bounces=2;C.glossy_bounces=2;C.transmission_bounces=3; C.transparent_max_bounces=4
C.use_light_tree=True; C.sample_clamp_indirect=3; C.blur_glossy=1.0
C.use_adaptive_sampling=False; C.samples=16
R.resolution_x=1920;R.resolution_y=1080; R.resolution_percentage=100
R.use_persistent_data=True
R.image_settings.file_format='PNG';R.image_settings.color_mode='RGB';R.image_settings.compression=16
R.fps=12; S.frame_start=0;S.frame_end=287
S.view_settings.view_transform='AgX'
S.view_settings.look='AgX - Medium High Contrast'
S.view_settings.exposure=-0.12
S.world=bpy.data.worlds.new('Morning bounce'); S.world.use_nodes=True
S.world.node_tree.nodes.get('Background').inputs[0].default_value=(1,.85,.68,1)
S.world.node_tree.nodes.get('Background').inputs[1].default_value=.19
random.seed(89)
U=random.uniform; choose=random.choice
V=Vector
def lo(x,l=0,h=1):return max(l,min(h,x))
def sm(x):x=lo(x);return x*x*(3-2*x)
def ramp(t,a,b):return sm((t-a)/(b-a))
def lerp(a,b,p):return a+(b-a)*p
def at(t,*marks):
    for (a,v),(b,w) in zip(marks,marks[1:]):
        if t<=b:return lerp(v,w,ramp(t,a,b))
    return marks[-1][1]
def rgb(h):
    if type(h) is not str:return h
    return tuple(((int(h[i:i+2],16)/255+.055)/1.055)**2.4 for i in [0,2,4])+(1,)
def tint(col,k):return tuple(max(0,i*k) for i in rgb(col)[:3])+(1,)
def clay(name,col,rough=.54,metal=.0,tex=1,printy=False,spec=.32):
    m=bpy.data.materials.new(name);m.use_nodes=True
    m.diffuse_color=rgb(col)
    n=m.node_tree.nodes; link=m.node_tree.links.new
    def node(ty,x,y):
        z=n.new('ShaderNode'+ty);z.location=x,y;return z
    p=n.get('Principled BSDF');p.location=300,80;n.get('Material Output').location=645,80
    p.inputs['Roughness'].default_value=rough;p.inputs['Metallic'].default_value=metal
    p.inputs['Specular IOR Level'].default_value=spec
    p.inputs['Base Color'].default_value=rgb(col)
    if not tex:return m
    tc=node('TexCoord',-1350,0).outputs['Object']
    def noise(freq,nx,ny,det=2.5,warp=.18):
        z=node('TexNoise',nx,ny);link(tc,z.inputs[0]);z.inputs['Scale'].default_value=freq;z.inputs['Detail'].default_value=det;z.inputs['Distortion'].default_value=warp
        return z.outputs['Fac']
    slow=noise(4.4,-1080,430,3,.6)
    tone=node('ValToRGB',-630,480); a,b=tone.color_ramp.elements
    a.position=.24;a.color=tint(col,1-.22*tex);b.position=.76;b.color=tint(col,1+.19*tex)
    link(slow,tone.inputs[0]);link(tone.outputs[0],p.inputs['Base Color'])
    def math2(op,a,b,x,y):
        z=node('Math',x,y);z.operation=op
        for j,v in enumerate([a,b]):
            if isinstance(v,(float,int)):z.inputs[j].default_value=v
            else:link(v,z.inputs[j])
        return z.outputs[0]
    micro=noise(86,-1090,-20,2,.13)
    bumpval=math2('MULTIPLY',micro,.227,-820,-30)
    if printy:
        # whorls: irregular, broken concentric arcs pressed into soft modelling clay
        v=noise(1.32,-1090,-370,1.6,.28)
        v=math2('SINE',math2('MULTIPLY',v,166.,-830,-350),0,-660,-340)
        v=math2('MULTIPLY',v,math2('MAXIMUM',math2('SUBTRACT',slow,.465,-800,240),0,-635,240),-485,-310)
        bumpval=math2('ADD',bumpval,math2('MULTIPLY',v,.76,-340,-270),-150,-260)
    h=math2('ADD',bumpval,slow,-95,85)
    b=node('Bump',95,0);b.inputs['Strength'].default_value=.62;b.inputs['Distance'].default_value=.036*tex
    link(h,b.inputs['Height']);link(b.outputs[0],p.inputs['Normal'])
    return m
mint=clay('01 | Pistachio clay','68C4AA',.49,0,1.05,True)
lightmint=clay('02 | Mint highlight','98DABE',.49,0,.9,True)
teal=clay('03 | Juniper clay','2F8375',.48,0,.9,True)
forest=clay('04 | Deep forest','1C5148')
shadow=clay('05 | Coffee shadow','342224',.63,0,.6)
terra=clay('06 | Fired clay','CC5834',.47,0,1,True)
red=clay('07 | Geranium','DF4929',.45,0,1,True)
darkred=clay('08 | Brick','943620',.46,0,.9)
ochre=clay('09 | Buttercup','F6AD32',.48,0,1.1,True)
yellow=clay('10 | Lemony glaze','FFD26D',.48,0,.9,True)
vanilla=clay('11 | Clotted cream','FFF0CA',.49,0,.9,True)
white=clay('12 | Milk','FFF8E4',.48,0,.8,True)
cocoa=clay('13 | Cacao','62301F',.53,0,1,True)
nut=clay('14 | Chestnut','9E4C28',.45,0,1,True)
latte=clay('15 | Toffee','D38947',.51,0,.85)
gold=clay('16 | Satin brass','E2A255',.34,.57,.55)
brass=clay('17 | Dark brass','AA6035',.38,.54,.58)
silver=clay('18 | Warm satin steel','D9D8C1',.30,.69,.5)
beanm=[clay('Roast / '+s,s,.43,0,1.12,True) for s in ['68311F','79402A','532619','88452A']]
coffee=clay('Espresso','682710',.26,0,.29,False,.53)
caramel=clay('Espresso | Honey edge','AF5420',.28,0,.26,False,.56)
foam=clay('Crema','C57230',.38,0,.68,True)
froth=clay('Biscuit','ECAC59',.36,0,.48)
milk=clay('Foam heart','FFF2CE',.41,0,.61)
steam=clay('Twisted sugar steam','FFF6D7',.64,0,.48)
def collect(name):
    global col
    col=bpy.data.collections.new(name);S.collection.children.link(col)
def place(name,data,pos,par=None,mat=None,rot=None):
    o=bpy.data.objects.new(name,data);col.objects.link(o)
    if mat:data.materials.append(mat)
    if par:o.parent=par
    o.location=pos
    if rot is not None:o.rotation_euler=rot
    return o
def root(name,pos=(0,0,0),par=None,rot=None):
    o=place(name,None,pos,par,None,rot);o.empty_display_size=.16;o.empty_display_type='PLAIN_AXES';return o
def mesh(name,verts,faces,mat,pos=(0,0,0),par=None,rot=None,smooth=True):
    d=bpy.data.meshes.new(name);d.from_pydata(verts,[],faces);d.update()
    if smooth:d.polygons.foreach_set('use_smooth',[True]*len(faces))
    return place(name,d,pos,par,mat,rot)
def bevel(obj,b,segs=4):
    if b:
        mod=obj.modifiers.new('Rounded by hand','BEVEL');mod.width=b;mod.segments=segs;mod.harden_normals=True
        norm=obj.modifiers.new('Soft facets','WEIGHTED_NORMAL');norm.keep_sharp=True
    return obj
def box(name,pos,dims,b,mat,par=None,rot=None):
    x,y,z=[d/2 for d in dims]
    vert=[(a*x,k*y,l*z) for l in (-1,1) for k in (-1,1) for a in (-1,1)]
    faces=[(0,2,3,1),(4,5,7,6),(0,1,5,4),(1,3,7,5),(3,2,6,7),(2,0,4,6)]
    return bevel(mesh(name,vert,faces,mat,pos,par,rot,False),b,6 if b>.07 else 4)
def lathe(name,pos,profile,mat,par=None,rot=None,N=56,rough=.0,sy=1,sx=1):
    verts=[];faces=[];seed=U(0,10)
    for k,(r,z) in enumerate(profile):
        for i in range(N):
            a=T*i/N; x,y=r*cos(a)*sx,r*sin(a)*sy
            w=rough*(.46*sin(3*a+seed)+.32*sin(6*a+.2+z*3)+.19*sin(a*11+z*5-seed)+.20*sin(4*a-seed))
            verts.append((x+w*cos(a)*min(r*5,1),y+w*sin(a)*min(r*5,1),z+rough*.55*min(r*6,1)*sin(3*a+seed+z)))
            if k:
                j=(k-1)*N+i;l=(k-1)*N+(i+1)%N;faces.append((j,l,l+N,j+N))
    if profile[0][0]>0.00001:faces.append(tuple(range(N-1,-1,-1)))
    if profile[-1][0]>0.00001:faces.append(tuple(range(len(verts)-N,len(verts))))
    return mesh(name,verts,faces,mat,pos,par,rot)
def cyl(name,pos,r,h,mat,b=.0,par=None,rot=None,N=64):
    b=min(r*.97,b,h*.49)
    if b>0:
        K=6 if b>.05 else 4
        pf=[(r-b+b*cos(a),c+b*sin(a))for c,t in [(-h/2+b,-pi/2),(h/2-b,0)] for a in [t+j*pi/(2*K) for j in range(K+1)]]
    else:pf=[(r,-h/2),(r,h/2)]
    o=lathe(name,pos,pf,mat,par,rot,N)
    for poly in o.data.polygons[-2:]:poly.use_smooth=False
    return o
def ball(name,pos,dims,mat,par=None,rot=None,N=28,w=.0):
    n=max(8,N//2)
    return lathe(name,pos,[(max(.000001,dims[0]*sin(a)), -dims[2]*cos(a))for a in [j*pi/n for j in range(n+1)]],mat,par,rot,N,w,dims[1]/dims[0])
face=(pi/2,0,0)
def disk(name,pos,r,h,mat,b=0,par=None,normal=face,N=60):return cyl(name,pos,r,h,mat,b,par,normal,N)
def path(name,pts,width,mat,par=None,cyc=False,weights=None,res=3,spline='POLY',rot=None):
    cv=bpy.data.curves.new(name,'CURVE');cv.dimensions='3D';cv.bevel_depth=width;cv.bevel_resolution=res;cv.resolution_u=10;cv.use_fill_caps=True
    s=cv.splines.new(spline)
    if spline=='BEZIER':
        s.bezier_points.add(len(pts)-1)
        for i,p in enumerate(pts):
            b=s.bezier_points[i];b.co=p;b.handle_left_type=b.handle_right_type='AUTO'
            if weights:b.radius=weights[i]
    else:
        s.points.add(len(pts)-1)
        for j,p in enumerate(pts):
            s.points[j].co=(*p,1)
            if weights:s.points[j].radius=weights[j]
    s.use_cyclic_u=cyc
    return place(name,cv,(0,0,0),par,mat,rot)
def curve(name,pts,width,mat,par=None,weights=None,cyc=False):
    return path(name,pts,width,mat,par,cyc,weights,4,'BEZIER')
def tor(name,pos,r,t,mat,par=None,rot=None,N=72,sy=1,w=0):
    o=path(name,[((r+w*sin(7*a))*cos(a),(r+w*sin(7*a))*sin(a)*sy,w*.5*sin(3*a))for a in [j*T/N for j in range(N)]],t,mat,par,True,res=4,rot=rot);o.location=pos;return o
def arc(name,pos,r,a1,a2,w,mat,par=None):
    x,y,z=pos
    return path(name,[(x+r*sin(a),y,z+r*cos(a))for a in [rad(lerp(a1,a2,t/36))for t in range(37)]],w,mat,par)
def rund(x,y,r,steps=12,extra=4):
    for a,b,c in [(x-r,y-r,0),(-x+r,y-r,pi/2),(-x+r,-y+r,pi),(x-r,-y+r,3*pi/2)]:
        for i in range(steps+1):
            d=c+i*pi/2/steps
            yield (a+cos(d)*r,b+sin(d)*r)
        for i in range(1,extra+1):
            t=i/(extra+1);yield (a*(1-2*t) if c in (0,pi) else a+cos(c+pi/2)*r,b*(1-2*t) if c in (pi/2,3*pi/2) else b+sin(c+pi/2)*r)
def edging(name,pos,x,y,r,b,mat,par=None,rot=None):
    o=path(name,[(a,k,0)for a,k in rund(x/2,y/2,r)],b,mat,par,True,res=4,rot=rot);o.location=pos;return o
def molded(name,pos,dims,r,b,mat,par=None,warp=.007,rot=None):
    x,y,z=[d/2 for d in dims]
    b=min(z*.99,r*.997,b)
    rings=[(b,-z, .97),(b,-z,1)]
    rings.extend((b-b*cos(t),-z+b+b*sin(t),1) for t in [lerp(-pi/2,0,i/9)for i in range(1,10)])
    rings.extend((0,lerp(-z+b,z-b,i/12),1)for i in range(1,12))
    rings.extend((b-b*cos(t),z-b+b*sin(t),1)for t in [lerp(0,pi/2,i/9)for i in range(10)])
    rings.append((b,z,.95))
    verts=[];faces=[]
    for k,(d,h,sc) in enumerate(rings):
        for i,(p,q) in enumerate(rund(x-d,y-d,r-d,14,22)):
            a=p*sc;v=q*sc
            verts.append((a+warp*(.44*sin(4*v+3*h)+.55*sin(9*v-2*h+a)),v+warp*(.6*sin(4*a+2*h)+.5*sin(10*a-6*h)),h+warp*.65*(sin(3*v+a*4)+.3*cos(10*v-a*6))))
        N=i+1
        if k>0:
            for j in range(N):
                a=(k-1)*N+j;b1=(k-1)*N+(j+1)%N;faces.append((a,b1,b1+N,a+N))
    faces.extend([tuple(range(N-1,-1,-1)),tuple(range(len(verts)-N,len(verts)))])
    return mesh(name,verts,faces,mat,pos,par,rot)
fonts={}
def lettering(txt,pos,w,mat,par=None,font='COOPBL',be=.006,th=.012,space=1.06,rot=face):
    if font not in fonts:fonts[font]=bpy.data.fonts.load('C:/Windows/Fonts/'+font+'.TTF')
    d=bpy.data.curves.new(txt,'FONT')
    d.body=txt;d.font=fonts[font];d.align_x='CENTER';d.align_y='CENTER';d.space_character=space
    d.extrude=0;d.bevel_depth=0;d.resolution_u=12
    o=place(txt,d,pos,par,mat,rot)
    bpy.context.view_layer.update()
    d.size=w/max(.0001,o.dimensions.x)
    d.bevel_depth=be;d.bevel_resolution=4;d.extrude=th
    return o
def key(o,f,**attrs):
    for prop,v in attrs.items():
        setattr(o,prop,v);o.keyframe_insert(data_path=prop,frame=f)
def scale(o,f,s):key(o,f,scale=(s,s,s))
def uv(n):
    for i in range(n):yield i*T/n

script=ROOT/'src/render.py'
exec(compile(script.read_text(encoding='utf-8-sig'),str(script),'exec'))
