# 12 exposures/sec. Grain and grade before frame doubling, no interpolation.
import subprocess as sp, sys, os
from pathlib import Path
from PIL import Image
project=Path(__file__).resolve().parent.parent
os.chdir(project)
grade="curves=r='0/0.016 0.155/0.145 0.51/0.52 0.755/0.793 1/1':g='0/0.017 0.155/0.144 0.51/0.521 0.76/0.804 1/1':b='0/0.029 0.14/0.15 0.52/0.535 0.76/0.803 1/0.99'"
grade+=",format=rgb24,vignette=angle=PI/7.2:eval=init:dither=1"
grade+=",scale=w=iw:h=ih:in_range=full:out_range=tv:out_color_matrix=bt709:flags=bicubic+accurate_rnd+full_chroma_int,format=yuv444p,unsharp=5:5:0.31:3:3:0.0,noise=c0s=4:c0f=t+u:c0_seed=57617"
video=grade+",format=yuv420p,fps=24:round=near"
import time
stream='--stream' in sys.argv
def encode(start,count,target):
    for n in ([] if stream else range(start,start+count)):
        file=Path('frames')/f'MOKA_{n:04d}.png'
        if not file.exists():raise RuntimeError(f'Frame {n} is missing')
        with Image.open(file) as im:assert im.size==(1920,1080)
    cmd=['ffmpeg','-hide_banner','-nostdin','-v','error','-xerror','-y','-threads','4','-framerate','12','-start_number',str(start),'-i','frames/MOKA_%04d.png','-ss',f'{start/12:.6f}','-i','sound/MOKA-MINI.wav','-t',f'{count/12:.6f}',
         '-filter_threads','4','-vf',video,'-c:v','libx264','-threads','6','-profile:v','high','-level','4.1','-crf','16','-preset','slow','-x264-params','keyint=48:min-keyint=6:aq-mode=3:aq-strength=0.86:deblock=-1,-1:force-cfr=1','-color_primaries','bt709','-color_trc','bt709','-colorspace','bt709','-color_range','tv','-c:a','aac','-b:a','256k','-ar','48000','-ac','2','-metadata','title=MOKA-MINI','-metadata','comment=Clay animation | 12 exposures per second | Original score, A Little Cup of Sun','-movflags','+faststart',target]
    if not stream:
        sp.run(cmd,check=True)
        return
    at=cmd.index('-start_number')
    cmd[at:at+4]=['-f','image2pipe','-vcodec','png','-i','pipe:0']
    with sp.Popen(cmd,stdin=sp.PIPE) as p:
        for i in range(start,start+count):
            file=Path('frames')/f'MOKA_{i:04d}.png'
            limit=time.monotonic()+180
            while True:
                if time.monotonic()>limit:raise RuntimeError(f'No complete exposure {i}')
                if file.is_file():
                    try:
                        with Image.open(file) as im:
                            assert im.size==(1920,1080)
                            im.verify()
                        payload=file.read_bytes()
                        if payload[-8:-4]==b'IEND':break
                    except (OSError,SyntaxError,ValueError):pass
                time.sleep(.35)
            p.stdin.write(payload)
            if i%12==11:print(f'{i+1}/{count} exposures',flush=True)
        p.stdin.close()
        if p.wait()!=0:raise RuntimeError('Encoder stopped')
def snap(target,frame,path):
    sp.run(['ffmpeg','-v','error','-nostdin','-y','-ss',f'{frame/12:.7f}','-i',target,'-frames:v','1','-update','1','-vf','scale=in_color_matrix=bt709:out_range=full:flags=spline+accurate_rnd+full_chroma_int,format=rgb24',path],check=True)
if __name__=='__main__':
    if len(sys.argv)>2:
        st,dur=map(int,sys.argv[1:3])
        target=f'proof/cut{st}.mp4'
        encode(st,dur,target)
        snap(target,0,f'proof/check{st}.png')
    else:
        encode(0,288,'MOKA-MINI.mp4')
        snap('MOKA-MINI.mp4',267,'MOKA-MINI.png')

