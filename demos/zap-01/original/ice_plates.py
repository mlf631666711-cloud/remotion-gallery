"""Re-render the baked, editable pour without procedural rebuilding or plugins."""
import sys
import bpy as B
from pathlib import Path
ROOT=Path(__file__).resolve().parent
S=B.context.scene
cp=B.context.preferences.addons['cycles'].preferences
cp.compute_device_type='OPTIX'
cp.get_devices()
for d in cp.devices:d.use=d.type=='OPTIX'
S.cycles.device='GPU'
S.cycles.samples=24
S.render.resolution_percentage=100
folder=ROOT/'plates'
folder.mkdir(exist_ok=True)
args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
frames=[int(x) for x in args] if args else range(1,103)
for n in frames:
    S.frame_set(n)
    if n<58:
        shot='jet';idx=n-1
        S.render.resolution_x=1296;S.render.resolution_y=1190
    else:
        shot='glass';idx=n-58
        S.render.resolution_x=631;S.render.resolution_y=1000
    S.render.filepath=str(folder/('%s%03d.png'%(shot,idx)))
    B.ops.render.render(write_still=True)
