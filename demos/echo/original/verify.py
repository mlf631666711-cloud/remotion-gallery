import numpy as np, subprocess as sp, json
for path in ['ECHO_1080p60.mp4','ECHO_4K60.mp4']:
    f=sp.Popen(['ffmpeg','-nostats','-v','error','-xerror','-i',path,'-map','0:v:0','-vf','scale=256:144:flags=fast_bilinear','-pix_fmt','gray','-f','rawvideo','-'],stdout=sp.PIPE)
    n=0; stats=[]
    while True:
        bb=f.stdout.read(256*144)
        if not bb:break
        im=np.frombuffer(bb,dtype=np.uint8).astype('f4')
        if n==0:first=im
        else:stats.append(abs(im-prev).mean())
        n+=1;prev=im
    assert n==1800 and f.wait()==0
    a=sp.check_output(['ffmpeg','-nostats','-v','error','-xerror','-i',path,'-map','0:a:0','-t','30','-acodec','pcm_f32le','-f','f32le','-'])
    a=np.frombuffer(a,'float32').reshape(-1,2)
    print(path, 'frames',n,'samples',len(a),'mean end to start frame delta',abs(prev-first).mean(),'stereo boundary delta',a[0]-a[-1], 'peak',np.max(abs(a)),'minimum motion',min(stats),'largest motion',max(stats))
    assert len(a)==1440000 and abs(prev-first).mean()<3.2
