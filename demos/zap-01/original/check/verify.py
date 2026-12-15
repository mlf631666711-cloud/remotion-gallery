from pathlib import Path
import subprocess as sp, numpy as np, cv2,json
from scipy import signal
from scipy.io.wavfile import read
import sys
def qa(movie,sheet):
    print(str(movie))
    meta=json.loads(sp.check_output(['ffprobe','-v','error','-show_streams','-show_format','-of','json',str(movie)]))
    v,a=meta['streams']
    print(v['codec_name'],v['width'],v['height'],v['nb_frames'],v['avg_frame_rate'],v['pix_fmt'],v['duration'],v['start_time'])
    print(a['codec_name'],a['sample_rate'],a['channels'],a['duration'],a['start_time'],meta['format']['size'])
    assert (v['width'],v['height'],v['nb_frames'],v['avg_frame_rate'],float(v['duration']))==(1920,1080,'1800','60/1',30.)
    assert float(a['start_time'])==float(v['start_time'])==0 and float(a['duration'])==30.
    pts=json.loads(sp.check_output(['ffprobe','-v','error','-select_streams','v:0','-show_entries','packet=pts','-of','json',str(movie)]))['packets']
    ts=np.sort([e['pts'] for e in pts])
    print('Video timestamp increments',np.unique(np.diff(ts)),v['time_base']); assert np.ptp(np.diff(ts))==0
    snd=sp.check_output(['ffmpeg','-v','error','-i',str(movie),'-vn','-f','s16le','-'])
    yy=np.frombuffer(snd,dtype='<i2').reshape(-1,2).mean(1)
    _,ww=read('art/ZAP-30.wav');ww=ww.mean(axis=1)
    for st in [0,3,7,12,14,16,20,26,29]:
        x=ww[st*48000:st*48000+48000]; y=yy[st*48000:st*48000+48000]
        lag=np.argmax(signal.correlate(y,x,mode='full'))-len(x)+1
        print('Audio',st,'sec drift in samples',lag,'correlation %.5f'%np.corrcoef(x,y)[0,1]);assert abs(lag)<2
    fc=cv2.VideoCapture(str(movie));l=[];d=[];prev=None; thumb=[]
    for i in range(1800):
        ok,f=fc.read();assert ok
        if i in (0,66,150,220,264,328,455,506,598,684,740,810,861,929,1021,1111,1179,1240,1310,1392,1497,1597,1688,1799):thumb.append(cv2.resize(f,(416,234),interpolation=cv2.INTER_AREA))
        m=cv2.resize(f,(160,90),interpolation=cv2.INTER_AREA);l.append(m.std())
        if i:d.append(cv2.absdiff(m,prev).mean())
        prev=m
    print('Smallest spatial std and smallest interframe motion',min(l),min(d))
    print('Lock-off at end',d[1792:1798])
    assert not fc.read()[0]
    assert min(l)>15
    mat=np.vstack([np.hstack(thumb[i:i+4]) for i in range(0,24,4)])
    cv2.imwrite(sheet,mat,[cv2.IMWRITE_JPEG_QUALITY,95])
    print('All 1800 video frames and 1440000 stereo samples checked')
for name in sys.argv[1:]:
    qa(Path('film')/(name+'.mp4'),'check/'+name+'-sheet.jpg')
