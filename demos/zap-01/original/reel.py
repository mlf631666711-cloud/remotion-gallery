"""Package editable camera takes, or render fresh plates from the editable .blend."""
import bpy as B,sys,math
from math import cos,sin,radians
from mathutils import Vector
from pathlib import Path
ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT))
from take import *
S=B.context.scene
D=B.data
turn=next(a for a in S.objects if a.name.startswith('Turntable'))
hinge=next(a for a in S.objects if a.name=='Scored panel pivot')
tab=next(a for a in S.objects if a.name=='Pull hinge')
cam=S.camera
keys=[(turn,'rotation_euler'),(tab,'rotation_euler'),(tab,'location'),(hinge,'rotation_euler'),(cam,'location'),(cam,'rotation_euler'),(cam.data,'lens')]
cmd=sys.argv[sys.argv.index('--')+1:]
labels=['01   /   Lid to logo','02   /   Macro','03   /   Citrus','04   /   Zero sugar','05   /   Pull tab','06   /   Carbonation','07   /   Triple','08   /   Insert','09   /   Hero','10   /   Complete orbit','11   /   Low-angle lift','12   /   Ice and can']
if cmd[0]=='build':
    for a,_ in keys:a.animation_data_clear()
    S.name='ZAP! 01  —  product takes'
    S.timeline_markers.clear()
    n=1
    for j,(shot,count) in enumerate(counts.items()):
        S.timeline_markers.new(labels[j],frame=n)
        for f in range(count):
            ang,spin,aim,w,sx,sy,pull=pose(shot,f/60)
            ang=radians(ang);tilt=radians(pull)
            turn.rotation_euler.z=radians(spin)
            tab.rotation_euler.x=tilt
            tab.location.y=-.0006-.00282*(1-cos(tilt));tab.location.z=.07324+.00282*sin(tilt)
            hinge.rotation_euler.x=radians(90*(1 if shot in ("pop","spiral","serve") else clamp((pull-8)/30)))
            dist=.353 if shot not in ('click','macro','flash') else .275
            cam.location=(0,-dist*cos(ang),aim/1000+dist*sin(ang))
            cam.rotation_euler=(Vector((0,0,aim/1000))-cam.location).to_track_quat('-Z','Y').to_euler()
            cam.data.lens=36*dist*1000/w
            for a,prop in keys:a.keyframe_insert(prop,frame=n)
            n+=1
    S.frame_start=1;S.frame_end=n-1;S.frame_set(n-30)
    S.render.resolution_x=960;S.render.resolution_y=2050
    S.render.resolution_percentage=100;S.render.filepath='//check/plate_'
    S.render.fps=60
    S.cycles.samples=32
    for scr in B.data.screens:
        for area in scr.areas:
            if area.type=='VIEW_3D':
                v=area.spaces.active
                v.region_3d.view_perspective='CAMERA';v.region_3d.view_camera_zoom=12
                v.overlay.show_overlays=False;v.shading.type='SOLID';v.shading.color_type='TEXTURE'
    B.ops.wm.save_as_mainfile(filepath=str(ROOT/'ZAP-01-30-Studio.blend'),compress=True)
elif cmd[0]=='plates':
    files=ROOT/'plates';files.mkdir(exist_ok=True)
    cp=B.context.preferences.addons['cycles'].preferences
    cp.compute_device_type='OPTIX';cp.get_devices()
    for d in cp.devices:d.use=d.type=='OPTIX'
    S.cycles.device='GPU'
    rates={'click':(100,16),'pop':(82,12),'trio':(82,12),'flash':(100,16),'final':(84,15),'turn':(100,14),'serve':(100,14),'spiral':(100,14)}
    n=1
    for shot,count in counts.items():
        if n>S.frame_end:break
        if len(cmd)>1 and shot not in cmd[1:]: n+=count;continue
        _,_,_,_,sx,sy,_=pose(shot,0)
        S.render.resolution_x=sx;S.render.resolution_y=sy
        S.render.resolution_percentage,S.cycles.samples=rates.get(shot,(100,24))
        for f in range(count):
            S.frame_set(n);n+=1
            S.render.filepath=str(files/(shot+'%03d.png'%f))
            B.ops.render.render(write_still=True)
