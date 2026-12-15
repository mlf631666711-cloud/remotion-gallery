"""Check the exported mix, 24 fps hold cadence, decode integrity and cut locations."""
from pathlib import Path
import sys, re, subprocess as sp, json, hashlib
import numpy as np
from scipy.io import wavfile
from scipy.signal import correlate
root=Path(__file__).resolve().parent.parent
from ear import read
import os
os.chdir(root)
target=Path(sys.argv[1]) if len(sys.argv)>1 else Path("MOKA-MINI.mp4")
duration=float(sys.argv[2]) if len(sys.argv)>2 else 24
meta=json.loads(sp.check_output(['ffprobe','-v','error','-show_streams','-show_format','-of','json',str(target)]))
vs,au=meta['streams']
for stream in (vs,au):assert abs(float(stream['duration'])-duration)<.01
assert vs['codec_name']=='h264' and vs['r_frame_rate']=='24/1' and vs['pix_fmt']=='yuv420p'
assert (vs['width'],vs['height'])==(1920,1080)
assert au['codec_name']=='aac' and au['channels']==2 and int(au['sample_rate'])==48000
def video(*args):
    return sp.check_output(['ffmpeg','-loglevel','error','-xerror','-threads','4','-i',str(target),'-an','-filter_threads','4',*args])
raw=video('-vf','scale=320:180:flags=area,format=gray','-f','rawvideo','-')
thumb=np.frombuffer(raw,dtype='uint8').reshape(-1,180,320)
assert len(thumb)==int(duration*24)
luma=thumb.mean(axis=(1,2));contrast=thumb.std(axis=(1,2))
assert luma.min()>16 and luma.max()<239 and contrast.min()>8
delta=np.abs(thumb.astype('f')[1:]-thumb[:-1]).mean(axis=(1,2))
pairs=delta[::2];actual=delta[1::2]
cutmarks=[24,48,72,102,132,150,186,204,234]
edits={str(frame):round(float(actual[frame-1]),2) for frame in cutmarks if frame<=len(actual)}
assert all(d>10 for d in edits.values()),edits
assert np.max(pairs)<1.4 and np.median(pairs)<.55
src=read("sound/MOKA-MINI.wav")[:round(duration*48000)];dest=read(target)[:len(src)]
assert len(dest)==len(src)
lag=correlate(dest[:,0],src[:,0],mode='full').argmax()-len(src)+1
corr=np.corrcoef(src.ravel(),dest.ravel())[0,1]
assert corr>.98 and abs(lag)<25
loud=sp.run(['ffmpeg','-v','info','-i',str(target),'-vn','-af','ebur128=peak=true','-f','null','-'],stdout=sp.PIPE,stderr=sp.PIPE).stderr.decode(errors='replace')
recap=loud.split('Summary:')[-1]
lufs=float(re.findall(r'I:\s*([-0-9.]+)\s*LUFS',recap)[-1])
peak=float(re.findall(r'Peak:\s*([-0-9.]+)\s*dBFS',recap)[-1])
assert peak<0
report=dict(file=target.name,bytes=target.stat().st_size,sha256=hashlib.sha256(target.read_bytes()).hexdigest(),duration=duration,video='1920 x 1080 / H.264 / 24 fps / 12 poses per second',frame_count=len(thumb),max_luma_difference_between_holds=round(float(pairs.max()),3),median_luma_difference_between_holds=round(float(np.median(pairs)),3),median_luma_difference_between_poses=round(float(np.median(actual)),3),cut_luma_deltas=edits,brightness_range=[round(float(v),2)for v in (luma.min(),luma.max())],audio='AAC 48 kHz stereo',mix_vs_AAC_correlation=round(float(corr),6),mix_vs_AAC_offset_samples=int(lag),LUFS=lufs,true_peak_dBTP=peak)
print(json.dumps(report,indent=2))
Path('proof').mkdir(exist_ok=True)
Path('proof',target.stem+'-QA.json').write_text(json.dumps(report,indent=2),encoding='utf8')
