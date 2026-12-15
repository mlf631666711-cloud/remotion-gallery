import numpy as np,subprocess as sp
from pathlib import Path
from scipy import signal as sf
def read(path,s=48000,ch=2):
    return np.frombuffer(sp.check_output(['ffmpeg','-loglevel','error','-i',str(path),'-ac',str(ch),'-ar',str(s),'-f','f32le','-']),np.float32).reshape(-1,ch).astype('d')
def pathfor(i):return next(Path('assets').glob(f'*-{i}.mp3'))
if __name__=='__main__':
    for src in sorted(Path('assets').glob('*.mp3')):
        s=24000;a=read(src,s).mean(axis=1)
        pk=np.max(abs(a));a/=pk
        peak=abs(a).argmax();onset=np.nonzero(abs(a)>.075)[0][0]
        print(src.name,'%.3fs, peak %.3f @ %.3fs, transient %.3fs'%(len(a)/s,pk,peak/s,onset/s))
        if src.name.startswith('sgossner'):
            y=a[onset:onset+16000];f=np.abs(np.fft.rfft(y,48000));pks=sf.find_peaks(f,distance=43)[0]
            print('  pitches',[(round(i/2,2),round(float(f[i]/f.max()),2))for i in pks[f[pks].argsort()[::-1][:9]]])
        else:
            # per 1/5 second level band graph
            l=s//5
            chunks=a[:len(a)//l*l].reshape(-1,l)
            scale=np.abs(np.fft.rfft(chunks*np.hanning(l),axis=1))
            for u,v in [(1,36),(36,196),(196,600),(600,2000)]:
                power=20*np.log10(np.sqrt((scale[:,u:v]**2).mean(axis=-1))+1e-9)
                print(f'{u*5:4d}', ' '.join(''.join(' .:+=oOX%#@'[int(np.clip(t,0,10))]for t in q)for q in np.array_split(np.pad((power-power.max()+37)/3.8,(0,(-len(power))%5)),(len(power)+4)//5)))
            print('  loudest transients',np.round(sf.find_peaks(abs(a),height=.49,distance=s*.34)[0]/s,3))
