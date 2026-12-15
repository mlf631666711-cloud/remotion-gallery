"""Blender 5.2, run on the included film project. Writes an intermediate array of product parts."""
import bpy,sys,pathlib
import numpy as np
from mathutils import Matrix
from collections import defaultdict
source=pathlib.Path(bpy.data.filepath)
dest=pathlib.Path(sys.argv[sys.argv.index('--')+1])
zap='ZAP' in source.name
s=bpy.context.scene
s.frame_set(730 if zap else 267)
bpy.context.view_layer.update()
deps=bpy.context.evaluated_depsgraph_get()
parts=defaultdict(list)
for o in s.objects:
 if o.type not in ['MESH','FONT','CURVE','SURFACE'] or o.hide_render:continue
 cid=o.users_collection[0].name[:2]
 if cid not in (['01'] if zap else ['01','02','03','04','06']):continue
 m=o.active_material
 if not m:continue
 if 'Ribbon of steam' in o.name:continue
 # Reduce the repetition in the web preview without editing the source file.
 if o.type in ['CURVE','FONT']:
  o.data.bevel_resolution=min(o.data.bevel_resolution,2)
  o.data.resolution_u=min(o.data.resolution_u,5)
 for mod in o.modifiers:
  if mod.type=='BEVEL':mod.segments=min(mod.segments,3)
  if mod.type=='SUBSURF':mod.levels=0
 deps.update()
 obj=o.evaluated_get(deps)
 root=o
 chain=[]
 while root.parent:
  chain.append(root.parent.name);root=root.parent
 mat=obj.matrix_world.copy()
 if zap:mat=root.matrix_world.inverted()@mat
 trans=Matrix.Rotation(-np.pi/2,4,'X')@mat
 ee=obj.to_mesh()
 if not ee or not ee.vertices:continue
 ee.transform(trans)
 ee.calc_loop_triangles()
 vs=np.empty(len(ee.vertices)*3,'f4');ns=vs.copy()
 ee.vertices.foreach_get('co',vs);ee.vertices.foreach_get('normal',ns)
 tri=np.empty(len(ee.loop_triangles)*3,'i4');ee.loop_triangles.foreach_get('vertices',tri)
 uv=np.zeros((len(ee.vertices),2),'f4')
 if zap and o.name.startswith('Label'):
  for lp in ee.loops:
   x,y=ee.uv_layers.active.data[lp.index].uv
   uv[lp.vertex_index]=[x,1.-y]
 obj.to_mesh_clear()
 if not tri.size:continue
 code='body'
 if zap:
  if 'Pull hinge' in chain:code='pull'
  elif 'Scored panel pivot' in chain:code='open'
  elif 'beads' in o.name:code='water'
 else:
  if cid=='06':code='cup' if 'Daisy cup' in chain else 'dish'
  elif cid=='03' and 'Hopper lid' in chain:code='lid'
  elif 'Brew selector' in chain:code='knob'
  elif cid=='04':code='filter'
  elif cid=='02':code='dials'
  elif cid=='01' and 'Tray' in o.name:code='tray'
 parts[(code,m.name)].append((np.column_stack((vs.reshape(-1,3),ns.reshape(-1,3),uv)),tri.reshape(-1,3)))
out={}
for (group,mat),arr in parts.items():
 a=[];b=[];offset=0
 for vs,fs in arr:
  a.append(vs);b.append(fs+offset);offset+=len(vs)
 name=group+'::'+mat.replace('/','-')
 out['v'+name]=np.vstack(a);out['i'+name]=np.vstack(b)
 print(name,offset)
np.savez(dest,**out)
