"""The cold serve. Lathed tumbler, rough-cut ice, bubbles and a gravity-driven ribbon of soda."""
import sys,os,time
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from studio import *
from mathutils import Matrix,Quaternion
import numpy as np
R=random.Random(3107)
S.cycles.max_bounces=12;S.cycles.transmission_bounces=10
S.cycles.glossy_bounces=5;S.cycles.transparent_max_bounces=8;S.cycles.sample_clamp_indirect=5.
S.render.image_settings.compression=10

S.view_settings.exposure=-1.40
world.inputs[0].default_value=(.58,.595,.82,1);world.inputs[1].default_value=.29
cold=collection("03  /  Citrus on ice")
def adopt(ob):
    for c in list(ob.users_collection): c.objects.unlink(ob)
    cold.objects.link(ob)
    ob.parent=None
    return ob
def crystal(name,base,rough,ior=1.4,transmission=1.,shine=0):
    ma,p=mat(name,base,0.,rough,shine)
    p.inputs['Transmission Weight'].default_value=transmission;p.inputs['IOR'].default_value=ior
    p.inputs['Coat Roughness'].default_value=.06
    return ma
def bumpiness(ma,freq,amt,dist):
    tree=ma.node_tree;p=tree.nodes.get('Principled BSDF')
    no=tree.nodes.new('ShaderNodeTexNoise');no.inputs['Scale'].default_value=freq;no.inputs['Detail'].default_value=3.5;no.location=(-660,-120)
    b=tree.nodes.new('ShaderNodeBump');b.inputs['Distance'].default_value=dist;b.inputs['Strength'].default_value=amt;b.location=(-280,-70)
    tree.links.new(no.outputs[0],b.inputs['Height']);tree.links.new(b.outputs[0],p.inputs['Normal'])
wall=crystal('Cold crystal',(.96,.986,1.),.049,1.493)
juice=crystal('Tangerine soda',(1.,.428,.018),.061,1.336,.686,.10)
stream=crystal('Citrus jet',(1.,.613,.109),.061,1.334,.811,.06)
ice=crystal('Hand cut ice',(.86,.947,1.),.095,1.32,.90,.04)
bumpiness(ice,4.9,.44,.00035)
bumpiness(stream,5.9,.22,.00014)
co2=crystal('CO2',(.99,.95,.82),.029,1.0,.6,.66)
cup=adopt(rev("Highball glass",[(.001,1.68),(20,1.68),(24,1.64),(26,.41),(26.3,.12),(26.8,0),(29.9,0),(30.42,.24),(30.86,.93),(31.2,1.92),(31.32,4.1),(36.95,111.8),(37.,112.8),(36.96,113.31),(36.71,113.69),(36.24,113.92),(35.78,113.99),(35.18,113.92),(34.71,113.58),(34.56,113.1),(34.54,112.4),(29.06,13.6),(28.97,12.61),(28.66,12.04),(28.2,11.58),(27.56,11.31),(26.1,11.15),(21.21,11.1),(.001,11.1)],wall,N=192))
# Broad emission card seen through the water. Mask it directly from camera so the collage shows around the glass.
def card(name,bl,br,tr,tl,tint,gain):
    m,p=mat(name,tint,0,.75)
    m.node_tree.nodes.get('Principled BSDF').inputs['Emission Color'].default_value=(*tint,1)
    p.inputs['Emission Strength'].default_value=gain
    o=adopt(mesh(name,[bl,br,tr,tl],[(0,1,2,3)],m,False))
    o.visible_camera=False;o.visible_shadow=False
    return o
card('Warm glow',(-98,85,-38),(110,85,-38),(110,85,130),(-98,85,130),(1.,.714,.34),1.21)
card('Cyan rim',(53,-5,-31),(59,86,-31),(59,86,136),(53,-5,136),(.51,.62,1.),.62)
card('Amber rim',(-58,85,-31),(-54,5,-31),(-54,5,136),(-58,85,136),(1.,.45,.046),1.32)
soft('Glass kicker',(.145,-.029,.128),.019,.208,.34,(.82,.9,1.),(0,0,.083))
soft('Glass edge',(-.092,-.105,.082),.017,.176,.36,(1.,.94,.85),(0,0,.061))
soft('Pour head',(-.081,-.136,.302),.175,.077,1.28,(1.,.98,.92),(-.05,0,.214))
soft('Ice light',(.103,.108,.203),.058,.143,.83,(1.,.945,.83),(0,0,.07))
soft('Strip | white rim',(-.088,.059,.12),.042,.145,.81,(1.,.968,.95),(0,0,.08))
def fluid_grid(name,H,N,material):
    vs=[(0.,0.,0.)]*(H*N)
    fs=[(i*N+k,i*N+(k+1)%N,(i+1)*N+(k+1)%N,(i+1)*N+k) for i in range(H-1) for k in range(N)]
    a=adopt(mesh(name,vs,fs,material))
    return a
L=40;N=117;G=98;Q=43
soda=fluid_grid('Meniscus',L,N,juice);jet=fluid_grid('Pour',G,Q,stream)
def beverage(t,rest):
    h=62+(101-62)*clamp((t+.04)/1.61)**.87 if not rest else 102
    rip=.21 if rest else 1.-.71*ease((t-1.27)/.73)
    j,i=np.indices((L,N));a=i*2*pi/N
    rtop=28.95+(h-13)*.0545
    r=np.where(j==0,.02,np.where(j==1,28.9,np.where(j==2,rtop-.14,np.maximum(.001,rtop*(1-(j-3)/(L-4))))))
    w=(1.8*np.sin(r*1.041-t*26+a*.18)+np.cos(3*a+2.1*t)+1.3*np.sin(7*a-7*t)*np.cos(r*.3-3*t)+.7*np.cos(a*13+t*9))
    z=np.where(j<2,11.2,np.where(j==2,h-9.,h+.88*(r/rtop)**8+w*rip*(.58+.41*(r/rtop))))
    arr=np.stack((r*np.cos(a),r*np.sin(a),z),axis=2).astype('f')
    soda.data.vertices.foreach_set('co',(arr*.001).ravel());soda.data.update()
    # Gravity sets the increasing velocity, taper and arrival time of each moving wave along the jet.
    jet.hide_render=rest or t>1.675
    if not jet.hide_render:
        j,i=np.indices((G,Q));a=i*2*pi/Q
        u=j/(G-1.)
        n=clamp((t-1.49)/.184)
        z0=174.9-95*n*n
        z1=min(z0-1,h-2.2)
        z=z1+(z0-z1)*u; dz=np.maximum(0.,163.2-z)
        tt=(np.sqrt(.36**2+2*9.81*dz*.001)-.36)/9.81
        grain=84*(t-tt)
        r=(6.3-2.5*tt/.118)*(1.+.089*np.sin(3.*a+grain)+.041*np.cos(5*a+grain*1.71)+.056*np.sin(a*2+grain*.62)+.047*np.cos(2*grain))*(1-.76*n)
        top=np.clip((z-159.)/16.,0.,1.)
        xx=-10.4+top*(8.7+3.*ease(t/1.4))+tt*171+np.cos(grain*.54)*.63+r*np.cos(a)*.82
        yy=-1.7-top*2.45-tt*25+.44*np.sin(grain*.37)+r*np.sin(a)*1.17
        arr=np.stack((xx,yy,z),axis=2).astype('f')
        jet.data.vertices.foreach_set('co',(arr*.001).ravel());jet.data.update()
    return h
card('Dark reflection',(23.,65.,-20.),(37.,65.,-20.),(31.,65.,135.),(20.,65.,135.),(.11,.04,.36),.34)
card('Citrus reflection',(-52.,55.,-20.),(-34.,55.,-20.),(-32.,55.,134.),(-54.,55.,134.),(1.,.25,.042),1.32)
# Off-axis cylinder cuts and rough-cut, softened ice bevels
cubes=[]
for j,(x,y,z,s) in enumerate([(-12,9,-35,23),(13,-6,-31,22),(4,15,-17,21),(-13,-8,-7.5,24),(14,-9,-3.6,22),(9,13,2.9,20),(-14,12,3.6,18)]):
    B.ops.mesh.primitive_cube_add(size=s/1000)
    a=adopt(C.object);a.name='Ice %02d'%(j+1);a.data.materials.append(ice)
    bv=a.modifiers.new('Melt','BEVEL');bv.width=R.uniform(.0029,.0047);bv.segments=6
    sub=a.modifiers.new('Subdivision','SUBSURF');sub.render_levels=2
    tex=D.textures.new('Fracture %s'%j,'CLOUDS');tex.noise_scale=.0075;tex.noise_depth=2
    disp=a.modifiers.new('Chips','DISPLACE');disp.texture=tex;disp.strength=.00114
    for face in a.data.polygons:face.use_smooth=True
    cubes.append((a,x,y,z,[R.uniform(-.53,.53) for _ in range(3)]))
# One indexed set of bead geometries. Move just the centres, keep the highlight geometry coherent.
def pearls(name,loc,rad,ma):
    B.ops.mesh.primitive_ico_sphere_add(subdivisions=1,radius=1)
    ico=C.object
    verts=np.array([tuple(v.co) for v in ico.data.vertices])
    faces=[tuple(f.vertices) for f in ico.data.polygons];n=len(verts)
    B.data.objects.remove(ico,do_unlink=True)
    parts=verts[None,:,:]*np.array(rad)[:,None,None]
    vs=parts+np.array(loc)[:,None,:]
    a=adopt(mesh(name,vs.reshape((-1,3)),[tuple(idx+k*n for idx in fc) for k in range(len(rad)) for fc in faces],ma))
    a.visible_shadow=False
    return a,parts
npR=np.random.default_rng(274)
nb=695
phase=npR.uniform(0,1,nb);speed=npR.uniform(.28,.98,nb)
radius=npR.uniform(.4,1,nb)**.55
phi=npR.uniform(0.,2*pi,nb)
gas,part=pearls('Lifting bubbles',np.zeros((nb,3)),npR.uniform(.32,1.03,nb)**1.31,co2)
pts=[];sizes=[]
for j in range(382):
    a=R.uniform(-1.61,1.61);z=R.uniform(4.,111.)
    rad=31.24+z*.0508
    pts.append([rad*sin(a),-rad*cos(a),z]);sizes.append(.14+.87*R.random()**3)
dew,_=pearls('Glass beads',pts,sizes,glass)
drip,gpart=pearls('Splash',np.zeros((49,3)),npR.uniform(.23,1.1,49),stream)
# Tilt the whole actual can around the lower rim. The view looks at the front and the open end.
turn.rotation_mode='QUATERNION'
tab.rotation_euler.x=radians(28.);tab.location.z=.07446
hinge.rotation_euler.x=radians(88.)
def config(t,shot):
    rest=shot=='glass'
    h=beverage(t,rest)
    for j,(o,x,y,z,rot) in enumerate(cubes):
        amp=.29 if rest else .84
        o.location=Vector((x+amp*cos(t*5+j),y+amp*sin(t*5+j),h+z+amp*1.48*sin(5*t+j*3)))*.001
        o.rotation_euler=tuple(rot[k]+amp*.17*sin(t*3+k+j*2) for k in range(3))
    z=14.+np.mod(phase+t*speed,1)*(h-14)
    rr=radius*(28.5+.052*(z-14))
    xyz=np.stack([np.cos(phi+.021*np.sin(z*.21+t*4))*rr,np.sin(phi+.021*np.sin(z*.21+t*4))*rr,z],axis=-1)
    gas.data.vertices.foreach_set('co',((part+xyz[:,None,:])*.001).astype('f').ravel());gas.data.update()
    drip.hide_render=rest or t>1.78
    if not drip.hide_render:
        a=np.arange(49)*5.146;u=np.mod(t*1.34+a*.38,1.);rr=6.+u*(21+4*np.sin(a*3))
        xyz=np.stack([np.cos(a)*rr+4.,np.sin(a)*rr-3.,h+u*(1.-u)*(76+64*np.cos(a*2.7))],axis=-1)
        drip.data.vertices.foreach_set('co',((gpart+xyz[:,None,:])*.001).astype('f').ravel());drip.data.update()
    prod.hide_render=rest
    if not rest:
        tilt=radians(118+13*ease(t/1.4)-52*ease((t-1.49)/.61))
        d=Vector((sin(tilt)*.971,-sin(tilt)*.24,cos(tilt))).normalized()
        zaxis=Vector((0,0,1));u=(zaxis-d*zaxis.dot(d)).normalized()
        v=u.cross(d)
        turn.rotation_quaternion=Matrix((v,u,d)).transposed().to_quaternion()
        pivot=Vector((-.011,-.0018,.161))+.001*Vector((-36,0,55))*ease((t-1.48)/.55)
        turn.location=pivot-d*.075+u*.0247
        aim=Vector((-.018,-.002,.124));cam.location=aim+Vector((.023,-.483,.072));look(cam,aim)
        ca.lens=36*.487/.209
        S.render.resolution_x=1296;S.render.resolution_y=1190
    else:
        aim=Vector((0,0,.058))
        elev=radians(16-8*ease(t/1.5));cam.location=aim+Vector((0,-.475*cos(elev),.475*sin(elev)));look(cam,aim)
        ca.lens=36*.475/.095;S.render.resolution_x=631;S.render.resolution_y=1000
def single(shot,f,proof=False):
    config(f/30,shot)
    folder=ROOT/('check' if proof else 'plates')
    path=folder/('%s%03d.png'%(shot,f))
    if path.exists() and not proof:return
    S.render.filepath=str(path)
    t=time.time()
    B.ops.render.render(write_still=True)
    print('FRAME',path.name,round(time.time()-t,3),flush=True)
args=sys.argv[sys.argv.index('--')+1:]
if args[0]=='proof':
    for arg in args[1:]:
        tag,f=arg.split(':');single(tag,int(f),True)
elif args[0]=='render':
    for shot in args[1:] or ('jet','glass'):
        for f in range(57 if shot=='jet' else 45):single(shot,f)
