"""Rebuild the original motion picture and score, or use --quick for a preview."""
from pathlib import Path
from subprocess import run
import argparse,sys
parser=argparse.ArgumentParser()
parser.add_argument('--quick',action='store_true',help='Render at 1280x720 with two samples')
args=parser.parse_args()
root=Path(__file__).resolve().parent
(root/'work').mkdir(exist_ok=True)
def execute(*args):run(args,cwd=root,check=True)
execute(sys.executable,'score.py')
w,s=(1280,2) if args.quick else (3840,12)
execute(sys.executable,'render.py','movie',str(w),str(s),'work/film.mp4')
name='ECHO_preview.mp4' if args.quick else 'ECHO_4K60.mp4'
execute('ffmpeg','-loglevel','error','-y','-i','work/film.mp4','-i','work/mix.wav','-map','0:v:0','-map','1:a:0','-c:v','copy','-c:a','aac','-b:a','320k','-ar','48000','-movflags','+faststart','-t','30',name)
if not args.quick:
    execute('ffmpeg','-loglevel','error','-y','-i',name,'-vf','scale=1920:1080:flags=lanczos:out_color_matrix=bt709,format=yuv420p','-c:v','libx264','-profile:v','high','-level','4.2','-crf','16.5','-preset','medium','-threads','14','-g','120','-color_primaries','bt709','-color_trc','bt709','-colorspace','bt709','-c:a','copy','-movflags','+faststart','ECHO_1080p60.mp4')
    execute(sys.executable,'verify.py')
print('Output:',root/name)
