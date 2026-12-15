from common import *
import subprocess
def encode(w):
    h=w*9//16
    file=ROOT/'deliver'/('Nightwave_FM_'+('4K' if h==2160 else '1080p')+'.mp4')
    vf=f'scale={w}:{h}:flags=neighbor:out_color_matrix=bt709:out_range=tv,format=yuv420p,setsar=1'
    args=['ffmpeg','-nostdin','-hide_banner','-loglevel','warning','-y',
        '-framerate','30','-start_number','0','-i',str(ROOT/'frames'/'%04d.png'),
        '-i',str(ROOT/'test'/'mix.wav'),'-map','0:v','-map','1:a','-vf',vf,'-r','30',
        '-c:v','libx264','-preset','medium' if w==1920 else 'fast','-profile:v','high',
        '-crf','12' if w==1920 else '13','-level:v','4.1' if w==1920 else '5.1',
        '-color_primaries','bt709','-colorspace','bt709','-color_trc','bt709','-color_range','tv',
        '-x264-params','aq-mode=3:aq-strength=0.8:deblock=-1,-1:ref=4','-g','60',
        '-threads','12','-c:a','aac','-b:a','320k','-ar','48000',
        '-movflags','+faststart','-metadata','title=夜航 FM | 把城市调成海','-t','32',str(file)]
    subprocess.run(args,check=True)
    print(file.name,file.stat().st_size,flush=True)
if __name__=='__main__':
    for w in [1920,3840]:encode(w)
    subprocess.run(['ffmpeg','-y','-v','error','-i',str(ROOT/'test'/'mix.wav'),'-c:a','pcm_s24le',str(ROOT/'deliver'/'Nightwave_FM_Stereo.wav')],check=True)

