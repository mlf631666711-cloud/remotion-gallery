"""Render 1920x1080 video from the same timeline as the page. Requires Python, Playwright, Chrome and FFmpeg."""
import base64,os,subprocess as sp,time,sys,argparse
from playwright.sync_api import sync_playwright
from build import build,root

ap=argparse.ArgumentParser()
ap.add_argument('--clean',action='store_true',help='Hide section headings')
ap.add_argument('--fps',type=int,default=30)
args=ap.parse_args()
page_path=build()
target=root
base='一张卡片，六种用法'+('（净版）' if args.clean else '')
silent=target/(base+'.silent.mp4')
out=target/(base+'.mp4')
start=time.monotonic()
with sync_playwright() as pw:
 b=pw.chromium.launch(channel='chrome',headless=True)
 p=b.new_page(viewport={'width':1280,'height':720})
 p.on('pageerror',lambda e:print(str(e),flush=True))
 p.goto(page_path.as_uri()+'#render')
 p.wait_for_function('window.ready===true',timeout=20000)
 proc=sp.Popen(['ffmpeg','-loglevel','error','-y','-f','image2pipe','-vcodec','mjpeg','-r',str(args.fps),'-i','-','-vf','scale=in_range=pc:out_range=tv:in_color_matrix=bt601:out_color_matrix=bt709,format=yuv420p','-color_primaries','bt709','-color_trc','bt709','-colorspace','bt709','-c:v','libx264','-crf','16','-preset','fast','-threads','7','-g',str(args.fps*5),'-keyint_min',str(args.fps*5),'-sc_threshold','0','-pix_fmt','yuv420p',str(silent)],stdin=sp.PIPE)
 try:
  for i in range(30*args.fps):
   raw=p.evaluate("""async a=>{await window.at(a[0],a[1]);return document.querySelector('canvas').toDataURL('image/jpeg',.965).split(',')[1]}""",[i/args.fps,not args.clean])
   proc.stdin.write(base64.b64decode(raw))
   if i%60==0:print(i,round(time.monotonic()-start,1),flush=True)
 finally:
  proc.stdin.close()
  rc=proc.wait()
  b.close()
 if rc:raise RuntimeError('ffmpeg')
audio=root/'media'/'music.mp3'
if audio.exists():
 sp.run(['ffmpeg','-v','error','-y','-i',str(silent),'-i',str(audio),'-map','0:v:0','-map','1:a:0','-c:v','copy','-c:a','aac','-b:a','256k','-t','30','-movflags','+faststart',str(out)],check=True)
 silent.unlink()
else:silent.replace(out)
print(out.name,round(time.monotonic()-start,1),flush=True)
