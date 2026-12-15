"""Build the local art-direction asset in Blender 5.x. Use in background after bake.py."""
import bpy, math, os, sys, pickle
import numpy as np
from pathlib import Path
from mathutils import Matrix,Vector
from collections import defaultdict
root=Path(__file__).resolve().parent.parent
w=root/'work'
bpy.ops.wm.read_factory_settings(use_empty=True)
scene=bpy.context.scene
scene.name='PRISM-01   /   Assembly & optics'
scene.render.engine='CYCLES'
scene.render.fps=60;scene.render.fps_base=1.0;scene.frame_start=1;scene.frame_end=960
scene.render.resolution_x=3840;scene.render.resolution_y=2160;scene.render.resolution_percentage=50
scene.cycles.samples=32
scene.cycles.use_denoising=True
scene.cycles.max_bounces=9
scene.cycles.transmission_bounces=8;scene.cycles.glossy_bounces=4;scene.cycles.transparent_max_bounces=12
scene.render.image_settings.file_format='PNG'
scene.view_settings.view_transform='AgX'
try:scene.view_settings.look='AgX - Medium High Contrast'
except:pass
scene.world=bpy.data.worlds.new('Carbon studio')
scene.world.use_nodes=True
node=scene.world.node_tree.nodes.get('Background')
node.inputs[0].default_value=(.018,.021,.026,1)
node.inputs[1].default_value=.72
scene.unit_settings.system='METRIC'
scene.unit_settings.length_unit='MILLIMETERS'
def collection(name,parent=None):
    c=bpy.data.collections.new(name)
    (parent or scene.collection).children.link(c)
    return c
def object_(label,c,data=None,p=None):
    x=bpy.data.objects.new(label,data);c.objects.link(x)
    if p:x.parent=p
    return x
def empty(label,c,p=None):
    x=object_(label,c,p=p);x.empty_display_type='PLAIN_AXES';x.empty_display_size=.006
    return x
def image(key):
    im=bpy.data.images.load(str(w/key))
    im.pack()
    return im
ink=image('decals.png');ink.colorspace_settings.name='Non-Color'
data=image('emit.png')
with open(w/'model.pkl','rb') as f:parts,mats=pickle.load(f)
main=collection('PRISM-01  |  Machined assembly')
control=collection('00  |  Axes',main)
body=empty('PRISM-01   •   master',control)
body.rotation_euler[0]=math.pi/2
groups={};centers={}
def pivot(g,x=0,y=0):
    key=(g,float(x),float(y))
    if key not in groups:
        label=['PCB','Rear lid','Power','Frame','Front glass','Light ring','Dial','Torx','Badge','Fittings'][g]
        groups[key]=empty('Axis   /   '+label,control,body)
        centers[key]=np.array([x,y,0.])
        groups[key].location=centers[key]*.001
    return key
def mat(label,meta):
    col=meta[:3];rough,met,fx=meta[3:]
    material=bpy.data.materials.new('P01   /   '+label)
    material.use_nodes=True
    graph=material.node_tree
    bs=next(v for v in graph.nodes if v.type=='BSDF_PRINCIPLED')
    bs.location=(300,220)
    graph.nodes.get('Material Output').location=(630,220)
    rgb=tuple(float(k)**2.2 for k in col)+(1.,)
    material.diffuse_color=rgb
    bs.inputs['Base Color'].default_value=rgb
    bs.inputs['Metallic'].default_value=met
    bs.inputs['Roughness'].default_value=rough
    if fx in [9,10]:
        material.diffuse_color=(.47,.58,.7,.12)
        bs.inputs['Metallic'].default_value=0
        bs.inputs['Transmission Weight'].default_value=1.
        bs.inputs['Base Color'].default_value=(.89,.94,.986,1.)
        bs.inputs['Roughness'].default_value=.052
        bs.inputs['IOR'].default_value=1.48
        x=graph.nodes.new('ShaderNodeMixShader');x.location=(617,220)
        tr=graph.nodes.new('ShaderNodeBsdfTransparent');tr.location=(302,392)
        graph.nodes.get('Material Output').location=(874,218)
        x.inputs[0].default_value=.58 if fx==9 else .37
        graph.links.new(bs.outputs[0],x.inputs[1]);graph.links.new(tr.outputs[0],x.inputs[2])
        graph.links.new(x.outputs[0],graph.nodes.get('Material Output').inputs[0])
    if fx in [3,4,11,12]:
        bs.inputs['Emission Color'].default_value=rgb
        bs.inputs['Emission Strength'].default_value=2.7 if fx!=11 else 5.
    if fx in [1,6]:
        tex=graph.nodes.new('ShaderNodeTexImage');tex.location=(-30,230)
        tex.image=ink if fx==1 else data
        if fx==1:graph.links.new(tex.outputs[0],bs.inputs['Alpha'])
        else:
            tex.interpolation='Closest'
            uv=graph.nodes.new('ShaderNodeTexCoord');uv.location=(-626,204)
            offset=graph.nodes.new('ShaderNodeVectorMath');offset.operation='ADD';offset.location=(-332,204)
            graph.links.new(uv.outputs['UV'],offset.inputs[0])
            drv=offset.inputs[1].driver_add('default_value',1).driver
            drv.expression='1-(frame-0.5)/960'
            graph.links.new(offset.outputs[0],tex.inputs[0])
            graph.links.new(tex.outputs[0],bs.inputs['Emission Color'])
            bs.inputs['Emission Strength'].default_value=3.6
            bs.inputs['Base Color'].default_value=(.014,.016,.021,1.)
    return material
palette={k:mat(k,v) for k,v in mats.items()}
batches=defaultdict(list)
for g,name,m,a,ind in parts:
    if g==7:
        u,v=a[:,:2].mean(axis=0)
        p=pivot(g,round(np.sign(u)*19.6,2),round(np.sign(v)*32.7,2))
    elif g in [6,8]:p=pivot(g,0,11.5)
    else:p=pivot(g)
    # skip zero area triangles from matching edge rings
    q=a[ind,:3]
    ok=np.linalg.norm(np.cross(q[:,1]-q[:,0],q[:,2]-q[:,0]),axis=1)>1.e-9
    batches[name,p,m].append((a,ind[ok]))
del parts
cc={}
for (name,p,m),chunks in batches.items():
    if name not in cc:cc[name]=collection(name,main)
    vs=[];faces=[];off=0
    for a,i in chunks:
        vs.append(a);faces.append(i+off);off+=len(a)
    v=np.vstack(vs)
    f=np.vstack(faces).astype(np.int32)
    if len(f)==0:continue
    pts=((v[:,:3]-centers[p])*.001).astype(np.float32)
    geo=bpy.data.meshes.new(name+'   /   '+m)
    geo.vertices.add(len(v));geo.vertices.foreach_set('co',pts.ravel())
    geo.loops.add(f.size);geo.loops.foreach_set('vertex_index',f.ravel())
    geo.polygons.add(len(f));geo.polygons.foreach_set('loop_start',np.arange(0,f.size,3,dtype='i4'))
    geo.polygons.foreach_set('use_smooth',np.ones(len(f),bool))
    if mats[m][-1] in (1,6):
        uv=geo.uv_layers.new(name='Legends')
        coords=v[:,8:10].copy()
        if mats[m][-1]==1:coords[:,1]=1.-coords[:,1]
        else:
            coords[:,0]=(coords[:,0]+coords[:,1]*38+.5)/418
            coords[:,1]=0
        uv.data.foreach_set('uv',coords[f.ravel()].ravel())
    geo.update(calc_edges=True)
    geo.normals_split_custom_set_from_vertices(v[:,3:6].tolist())
    obj=object_(name[:2]+'   '+m,cc[name],geo,groups[p])
    geo.materials.append(palette[m])
    if mats[m][-1] in (1,6,9,10):obj.visible_shadow=False
print('Built sections',len(cc),'meshes',len(batches),flush=True)
light=collection('13  |  Studio')
lens=bpy.data.cameras.new('PRISM camera')
cam=object_('Film camera',light,lens,body);cam.rotation_mode='QUATERNION'
lens.sensor_width=36.;lens.clip_start=.00014;lens.clip_end=3.;lens.display_size=.021
scene.camera=cam
rig=np.load(w/'rig.npy')
prev=None
for row in rig:
    fr=int(row[0])
    if fr%3!=1 and fr not in (343,344,960):continue
    eye=row[1:4];basis=row[4:13].reshape(3,3);f,sx,sy,dist=row[13:17];dz=row[17:27];turn=row[27]
    cam.location=eye*.001
    qu=Matrix(basis.tolist()).to_quaternion()
    if prev and qu.dot(prev)<0:qu.negate()
    prev=qu.copy()
    cam.rotation_quaternion=qu
    cam.keyframe_insert('location',frame=fr);cam.keyframe_insert('rotation_quaternion',frame=fr)
    lens.lens=f;lens.shift_x=sx;lens.shift_y=sy
    lens.dof.focus_distance=dist*.001
    for prop in ('lens','shift_x','shift_y'):lens.keyframe_insert(prop,frame=fr)
    lens.dof.keyframe_insert('focus_distance',frame=fr)
    for key,axis in groups.items():
        g=key[0]
        if g==0:continue
        axis.location[2]=.001*dz[6 if g==8 else g]
        axis.keyframe_insert('location',index=2,frame=fr)
        if g in [6,7]:
            axis.rotation_euler[2]=turn if g==6 else dz[g]*.59
            axis.keyframe_insert('rotation_euler',index=2,frame=fr)
for m,t in [('01  /  Knurl',0),('02  /  Reveal',2.2),('03  /  Output',4.43),('04  /  Transducer',5.71),('05  /  Exploded',7.53),('06  /  Lock',9.61),('07  /  Signal',10.44),('08  /  Volume',12.04),('09  /  Hero',14.46)]:
    scene.timeline_markers.new(m,frame=round(60*t)+1)
def area(name,pos,U,V,color,energy):
    d=bpy.data.lights.new(name,'AREA')
    d.shape='RECTANGLE';d.size=U;d.size_y=V;d.energy=energy;d.color=color
    o=object_(name,light,d)
    o.location=pos
    o.rotation_euler=Vector([-v for v in pos]).to_track_quat('-Z','Y').to_euler()
    return o
area('Top ribbon',(.013,-.032,.103),.148,.013,(.79,.86,1.),.59)
area('Red rim',(-.088,.035,-.038),.007,.077,(1,.012,.004),.32)
area('Edge bank',(-.082,-.034,.026),.012,.158,(.86,.94,1.),.48)
scan=area('Moving strip',(.069,-.131,.078),.009,.197,(.78,.87,1.),.46)
for fr,x in [(1,-.11),(146,.093),(241,-.109),(346,.067),(491,-.139),(623,.093),(740,-.105),(839,.122),(960,-.14)]:
    scan.location.x=x;scan.rotation_euler=(-scan.location).to_track_quat('-Z','Y').to_euler()
    scan.keyframe_insert('location',frame=fr);scan.keyframe_insert('rotation_euler',frame=fr)
scene.frame_set(1)
# Portable lighting.
area('Cold edge',(.075,.047,.01),.012,.119,(.73,.85,1.),.86)
area('Soft key',(-.037,-.145,.063),.105,.08,(.97,.985,1.),.86)
note=bpy.data.texts.new('Read me  ·  PRISM-01')
note.write('PRISM-01   /   3D design asset\nFrame 1–960 at 60 fps. Use timeline markers to explore each view.\nThe assembly shot is centred on frame 463. Product dimensions in millimetres.\nMastering, optical aperture transition, audio and type are handled by src/render.py and src/score.py in the companion project.\n')
scene.frame_set(458)
for screen in bpy.data.screens:
    for area_ in screen.areas:
        if area_.type=='VIEW_3D':
            v=area_.spaces.active;v.clip_start=.0001;v.clip_end=10
            v.overlay.show_overlays=False
            v.shading.type='SOLID';v.shading.color_type='MATERIAL';v.shading.show_cavity=True
            v.shading.cavity_type='BOTH'
            v.region_3d.view_distance=.18;v.region_3d.view_perspective='CAMERA'
            v.region_3d.view_camera_zoom=5
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(root/'PRISM-01-Assembly.blend'),compress=True)

