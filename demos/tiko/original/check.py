import subprocess as sp,json,sys,numpy as np
from PIL import Image,ImageDraw
def probe(path):
    r=sp.check_output(['ffprobe','-v','error','-show_entries','stream=codec_name,width,height,pix_fmt,r_frame_rate,nb_frames,duration,sample_rate,channels,channel_layout,color_space:format=duration,bit_rate,size','-of','json',path])
    data=json.loads(r)
    print(json.dumps(data,indent=2))
    assert float(data['format']['duration'])==30.0
    assert data['streams'][0]['nb_frames']=='1800'
    assert data['streams'][0]['r_frame_rate']=='60/1'
    assert data['streams'][1]['channels']==2
    assert float(data['streams'][1]['duration'])==30.0
def inspect(path):
    w,h=352,198
    p=sp.Popen(['ffmpeg','-v','error','-xerror','-i',path,'-map','0:v','-vf',f'scale={w}:{h}:flags=area','-pix_fmt','rgb24','-f','rawvideo','-'],stdout=sp.PIPE)
    frames=0;prev=None;delta=[];av=[];dups=[]
    stamps=[0,.56,1.19,1.75,2.45,3.38,4.45,5.54,6.06,7.25,8.04,9.54,9.99,10.74,11.8,12.47,13.48,14.24,15.17,16.52,17.89,18.68,19.75,20.32,21.32,22.21,23.73,24.7,25.48,26.35,27.42,28.41,29.49,29.98]
    indices=[round(t*60) for t in stamps]
    image=Image.new('RGB',(w*4,(h+15)*((len(indices)+3)//4)),(34,34,34))
    d=ImageDraw.Draw(image)
    while True:
        raw=p.stdout.read(w*h*3)
        if not raw:break
        cur=np.frombuffer(raw,dtype='u1').reshape((h,w,3))
        if prev is not None:
            if np.array_equal(prev,cur):dups.append(frames)
            delta.append(float(np.abs(cur.astype('i2')-prev).mean()))
        av.append(float(cur.mean()))
        if frames in indices:
            j=indices.index(frames)
            x=(j%4)*w;y=(j//4)*(h+15)
            image.paste(Image.fromarray(cur),(x,y))
            d.text((x+5,y+h+1),f'{frames/60:.3f} s')
        prev=cur
        frames+=1
    print('decoded',frames,'mean pixel range',min(av),max(av),'exact duplicate pairs',len(dups))
    print('max changes',[(round((int(k)+1)/60,3),round(delta[k],2)) for k in np.argsort(delta)[-14:]])
    print('seams',[(t,round(delta[round(t*60)-1],2)) for t in [1.533,6.289,9.687,10.56,14.046,17.56,21.225,22.39,26.606]])
    image.save('qc.png')
    assert p.wait()==0 and frames==1800
for path in sys.argv[1:]:probe(path)
inspect(sys.argv[1])
