"""30-second edit, 60 fps archival master and compatible sharing copy."""
import subprocess as sp
from pathlib import Path
import os,sys
ROOT=Path(__file__).resolve().parent
os.chdir(ROOT)
check=ROOT/'check'
film=ROOT/'film'
film.mkdir(exist_ok=True);check.mkdir(exist_ok=True)
def run(args):
    sp.run(['ffmpeg','-y','-hide_banner','-v','error',*map(str,args)],check=True)
def share():
    run(['-i',film/'ZAP-01-30-Master.mp4','-map','0:v:0','-map','0:a:0','-c:a','copy','-c:v','libx264',
         '-threads',9,'-pix_fmt','yuv420p','-level:v','4.2','-preset','fast','-profile:v','high','-crf',17,'-maxrate','19M','-bufsize','28M',
         '-color_range','tv','-color_primaries','bt709','-color_trc','bt709','-colorspace','bt709','-movflags','+faststart',film/'ZAP-01-30.mp4'])
if __name__=='__main__':
    if 'share' not in sys.argv:
        runpy=[sys.executable,'-u','edit.py']
        sp.run(runpy+['master'],check=True)
        sp.run(runpy+['poster'],check=True)
    print('Master ready',flush=True)
    share()
    print('Viewing copy ready',flush=True)
