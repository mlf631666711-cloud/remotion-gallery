"""Decode the complete master; sample montage and inter-frame metrics from the delivered encode."""
import numpy as np, cv2, json,subprocess,sys
from pathlib import Path
from PIL import Image
from proof import sheet
root=Path(__file__).resolve().parent.parent
def check(f):
    p=json.loads(subprocess.check_output(['ffprobe','-v','error','-show_entries','stream=codec_type,codec_name,width,height,avg_frame_rate,color_space,color_transfer,color_primaries,nb_frames,duration,sample_rate,channels,start_time:format=size,duration','-of','json',str(f)]))
    v,a=p['streams'];assert int(v['nb_frames'])==960 and float(p['format']['duration'])==16.
    assert v['avg_frame_rate']=='60/1' and int(a['channels'])==2 and int(a['sample_rate'])==48000
    cmd=['ffmpeg','-v','error','-xerror','-i',str(f),'-map','0:v','-vf','scale=480:270:flags=area','-pix_fmt','rgb24','-f','rawvideo','-']
    decoder=subprocess.Popen(cmd,stdout=subprocess.PIPE)
    ft=np.array([0,.4,1.35,2.09,2.76,3.7,4.42,5.22,5.29,5.445,5.54,5.71,6.11,6.76,7.11,7.58,8.42,9.15,9.46,9.79,10.38,11.21,11.85,12.89,13.31,13.82,14.58,15.98])
    gts=[(5.2,5.75),(6.55,7.12),(9.29,9.82),(12.97,13.8)]
    detail={x for l,r in gts for x in range(round(l*60),round(r*60),4)}
    focus=set(np.rint(ft*60).astype('i4'))
    frames=[];changes=[];luma=[];near=[];prev=None;i=0
    while 1:
        raw=decoder.stdout.read(480*270*3)
        if not raw:break
        pic=np.frombuffer(raw,dtype='u1').reshape((270,480,3))
        y=cv2.cvtColor(pic,cv2.COLOR_RGB2GRAY)
        if prev is not None:changes.append(np.mean(cv2.absdiff(y,prev)))
        prev=y
        luma.append(float(np.mean(y)))
        if i in focus:frames.append((f'{i/60:.3f} s',Image.fromarray(pic)))
        if i in detail:near.append((f'{i/60:.3f} s',Image.fromarray(pic)))
        i+=1
    assert decoder.wait()==0 and i==960
    if v['width']==3840:
        sheet(frames,'proof/master.jpg',425,4)
        sheet(near,'proof/transitions.jpg',289,5)
    changes=np.array(changes)
    top=changes.argsort()[::-1][:10]
    p['motion']={'identical_frames':int((changes==0).sum()),'luma_range':[min(luma),max(luma)],'max_changes':[(round(float(j+1)/60,3),round(float(changes[j]),2)) for j in top]}
    y=np.frombuffer(subprocess.check_output(['ffmpeg','-v','error','-xerror','-i',str(f),'-map','0:a','-f','f32le','-ar','48000','-']),dtype='f4').reshape(-1,2)
    p['audio']={'peak_dBFS':float(20*np.log10(abs(y).max())),'RMS_by_second':[round(float(10*np.log10((x*x).mean()+1e-12)),2) for x in np.split(y[:768000],16)],'last_40ms':float(np.max(abs(y[-1920:])))}
    print(json.dumps(p,ensure_ascii=False,indent=2),flush=True)
    (root/'proof'/(f.stem+'.json')).write_text(json.dumps(p,indent=2),encoding='utf8')
if __name__=='__main__':
    for file in ['PRISM-01_4K60.mp4','PRISM-01_1080p60.mp4']:check(root/file)

