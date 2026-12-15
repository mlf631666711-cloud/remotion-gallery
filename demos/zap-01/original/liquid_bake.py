"""Store vertex positions of the 30 fps soda shot for editing with no simulation cache."""
import bpy as B
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from pour import *
S.name='ZAP! 01   /   Pour and serve'
S.render.fps=30;S.frame_start=1;S.frame_end=102
S.timeline_markers.new('01  /  POUR    30 fps',frame=1)
S.timeline_markers.new('02  /  SERVE    30 fps',frame=58)
B.context.view_layer.update()
moving=(soda,gas,drip,jet)
frames=[]
tracks=[(turn,'location'),(turn,'rotation_quaternion'),(cam,'location'),(cam,'rotation_euler'),(ca,'lens'),(jet,'hide_render'),(drip,'hide_render')]
for a,*_ in cubes:tracks.extend([(a,'location'),(a,'rotation_euler')])
parentParts=[o for o in prod.all_objects if o.type in ('MESH','CURVE')]
for i in range(102):
    serving=i>=57
    config((i-57 if serving else i)/30.,'glass' if serving else 'jet')
    prod.hide_render=False
    for o,key in tracks:o.keyframe_insert(key,frame=i+1)
    for o in parentParts:
        o.hide_render=serving
        if i in [0,56,57,101]:
            o.keyframe_insert('hide_render',frame=i+1)
            o.hide_viewport=serving
            o.keyframe_insert('hide_viewport',frame=i+1)
    for o in (jet,drip):
        o.hide_viewport=o.hide_render;o.keyframe_insert('hide_viewport',frame=i+1)
    snap=[]
    for o in moving:
        v=np.empty(3*len(o.data.vertices),np.float32)
        o.data.vertices.foreach_get('co',v)
        snap.append(v)
    frames.append(snap)
for j,ob in enumerate(moving):
    ob.data.vertices.foreach_set('co',frames[0][j])
    ob.shape_key_add(name='Basis',from_mix=False)
    for i in range(1,len(frames)):
        if j>=2 and i>51:break
        key=ob.shape_key_add(name='Pour %03d'%(i+1),from_mix=False)
        key.data.foreach_set('co',frames[i][j])
        for f,value in [(i,0),(i+1,1),(i+2,0)]:
            key.value=value
            key.keyframe_insert('value',frame=f)
S.render.resolution_percentage=100;S.render.resolution_x=1296;S.render.resolution_y=1190
S.render.filepath='//check/liquid_'
S.frame_set(34)
for scr in B.data.screens:
    for area in scr.areas:
        if area.type=='VIEW_3D':
            v=area.spaces.active;v.region_3d.view_perspective='CAMERA'
            v.overlay.show_overlays=False;v.shading.type='SOLID';v.shading.color_type='TEXTURE'
B.ops.wm.save_as_mainfile(filepath=str(ROOT/'ZAP-01-Pour.blend'),compress=True)
