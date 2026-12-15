"""Mastering and distribution copies. Keep the H.264 frames of the GPU master intact."""
import subprocess
from pathlib import Path
base=Path(__file__).resolve().parent.parent
master=base/'PRISM-01_4K60.mp4';small=base/'PRISM-01_1080p60.mp4'
def ff(*args):
    subprocess.run(['ffmpeg','-hide_banner','-nostdin','-loglevel','error','-y',*map(str,args)],cwd=base,check=True)
tag=['-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-movflags','+faststart+write_colr','-metadata','title=PRISM-01','-metadata','comment=Portable Bluetooth DAC • Concept film']
ff('-i','work/picture.mp4','-i','work/original.wav','-map','0:v:0','-map','1:a:0','-c:v','copy','-bsf:v','h264_metadata=colour_primaries=1:transfer_characteristics=1:matrix_coefficients=1','-c:a','aac','-b:a','320k','-ar',48000,'-t',16,*tag,master)
print('4K60',master.stat().st_size,flush=True)
ff('-ss',14.65,'-i',master,'-frames:v',1,'-q:v',1,'-pix_fmt','yuvj444p','PRISM-01.jpg')
ff('-i',master,'-vf','scale=1920:1080:flags=lanczos','-c:v','libx264','-preset','fast','-crf','16.7','-profile:v','high','-pix_fmt','yuv420p','-c:a','copy',*tag,small)
print('1080p60',small.stat().st_size,flush=True)
