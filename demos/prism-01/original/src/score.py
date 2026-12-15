"""PRISM · original stereo sound design. Continuous control curves and physical transients."""
from pathlib import Path
from math import pi
import numpy as np
from scipy import signal,ndimage
from scipy.io import wavfile
from sequence import dial_angle, DURATION, FPS
root=Path(__file__).resolve().parent.parent
rng=np.random.default_rng(505)
sr=48000
N=int(DURATION*sr)
m=np.zeros((N,2));send=m.copy()
sine=np.sin
def t_(length):return np.arange(round(sr*length))/sr
def sinep(t):return sine(2*pi*t)
def pitch(n):return 440*2**((n-69)/12)
def filt(y,cut,mode):
    return signal.sosfilt(signal.butter(3,cut,mode,fs=sr,output='sos'),y,axis=0)
def air(t,l=70,h=6000):
    x=filt(rng.standard_normal(len(t)),[l,h],'bandpass')
    return x/max(.001,np.std(x))
def put(start,x,amp=1,pan=0,wet=.22):
    x=x*amp
    if len(x.shape)==1:
        a=(np.clip(pan,-1,1)+1)*pi*.25
        x=np.stack([x*np.cos(a),x*np.sin(a)],1)
    i=int(round(start*sr))
    j1=max(-i,0);j2=min(len(x),N-i)
    if j2<=j1:return
    m[i+j1:i+j2]+=x[j1:j2];send[i+j1:i+j2]+=x[j1:j2]*wet
def curve(t,a,d):return (1-np.exp(-t/a))*np.exp(-t/d)
def strike(start,f,a,d=.063,pan=0,wet=.35):
    t=t_(d*6)
    s=0
    for n,r in enumerate([1,1.516,2.321,3.017,4.247,5.91]):
        if f*r>15900:continue
        s+=np.exp(-t*(1+n*.6)/d)*sinep(f*r*t+.07*np.exp(-110*t))/(1+n*.7)
    put(start,s*(1-np.exp(-t*3900)),a,pan,wet)
def tick(start,a=.15,tone=1,pan=0,soft=1):
    t=t_(.15)
    snap=air(t,3100,14200)*curve(t,.00018,.0029*soft)*.49
    contact=sinep(930*t*tone+2.8*(1-np.exp(-t*340)))*curve(t,.00016,.005*soft)
    tap=air(t,560,1170)*curve(t,.00022,.011)*.34
    body=sinep(238*t*tone+.32*(1-np.exp(-t*205)))*curve(t,.0004,.018)*.72
    put(start,(snap+contact+tap+body),a,pan,.14)
    strike(start+.0004,2650*tone,a*.26,.014*soft,pan,.1)
    put(start+.009,(snap*.5+tap)*.42,a,-pan*.65,.25)
def force(b,a=.5,f=44,d=.19):
    t=t_(max(1.6,8*d))
    p=f*t+1.95*(1-np.exp(-t*70))+.719*(1-np.exp(-t*280))
    s=sinep(p)+.21*sinep(p*2+.04)+.08*sinep(p*3.003+.06)
    x=np.tanh(1.52*s)*curve(t,.0011,d)
    put(b,x,a,0,.075)
    put(b,air(t,210,1700)*curve(t,.0008,.017),a*.21,0,.05)
    put(b,air(t,36,93)*curve(t,.06,.34),a*.13,0,.018)
def sweep(b,d=.38,amp=.18,pan=1,h=1.,bass=True):
    t=t_(d*2.2);v=(t-d)/d
    shape=np.exp(-(v**2)*np.where(v<0,5.3,21.))
    x=air(t,240*h,1330*h)*.5+air(t,1450*h,8200*h)*.115+air(t,87*h,270*h)*.32
    x+=air(t,480*h,2110*h)*.27*np.exp(-(v**2)*54)
    p=np.tanh(v*4)
    z=sinep(np.cumsum((1.-p*.48)*75*h)/sr+np.sin(t*13)*.27)
    x+=z*(.56 if bass else .133)
    put(b-d,x*shape,amp,pan*p*.82,.26)
    put(b-d,air(t,2160*h,8750*h)*shape**1.63,.065*amp,-pan*p*.51,.22)
def chord(b,keys,a,d=1.2,attack=.15,sendlevel=.49):
    t=t_(d*3)
    for i,k in enumerate(keys):
        f=pitch(k)
        for j in [-1,1]:
            p0=rng.uniform(-.1,.1)
            ph=f*t*(1+.0021*j)+.035*sinep(.45*t+j*.132)+p0
            x=sinep(ph)+.287*sinep(2*ph+.08)+.21*sinep(3*ph+.25*sinep(.072*t))+.057*sinep(5*ph)
            env=curve(t,attack,d*.57)
            put(b+.017*i,x*env,a/(1+.24*i),j*(.39+.17*(i%3)),sendlevel)
def bell(b,k,a,d=.29,pan=0,wet=.64):
    t=t_(d*6);p=pitch(k)*t
    ph=.07*sinep(3.001*p)*np.exp(-t/.065)+.038*np.exp(-t/.037)
    x=(sinep(p+ph)+.22*sinep(2.003*p+.025)*np.exp(-5*t)+.16*sinep(4.01*p)*np.exp(-11*t))*curve(t,.0035,d)
    put(b,x,a,pan,wet)
    for j in range(2):put(b+.1875*(j+1),x*([.17,.091][j]),a,(-1)**j*.63,.5)
def bass(b,k,a,d):
    t=t_(d*6)
    p=pitch(k)*t+.144*np.sin(t*6)*np.exp(-t*3)
    s=sinep(p)+.29*sinep(2*p+.03)+.17*sinep(3*p+.03)+.145*sinep(4*p+.06)*np.exp(-t*7)
    s=np.tanh(1.22*s)
    put(b,s*curve(t,.008,d),a,0,.029)
def hat(b,a=.036,d=.026,pan=0):
    t=t_(d*7)
    x=air(t,6920,13700)+.22*sinep(t*7723)+.13*sinep(t*4779)
    put(b,x*curve(t,.00042,d),a,pan,.14)
def metal(b,a,pan=0):
    t=t_(.43)
    x=sinep(163*t+.89*(1-np.exp(-228*t)))*curve(t,.00036,.041)
    y=air(t,1040,7100)*curve(t,.00048,.018)+.24*air(t,2400,12000)*curve(t,.00056,.058)
    put(b,x+.57*y,a,pan,.26)
    put(b+.013,.42*y,a,pan-.16,.12)
    strike(b,623,a*.27,.056,pan,.46)
# Quiet air and tonal bed
t=t_(16)
for pan in [-1,1]:
    airbed=.022*air(t,80,243)+.005*air(t,310,1100)+.0019*air(t,1700,6300)
    v=np.interp(t,[0,.31,1.8,2.28,3.92,4.15,5.,5.6,6.7,7.21,8.52,9.8,10.17,11.71,12.94,13.56,15.,16.],[.48,.81,1.25,.37,1.21,.69,.38,.91,1.11,.72,.66,.85,.34,.55,.65,1.,.32,0])
    put(0,airbed*v,.71,pan,.42)
chord(-.75,[38,45,52,65],.059,2.43,.61)
chord(1.99,[38,50,57,64],.052,2.14,.157)
chord(4.02,[34,46,53,62],.042,1.44,.137)
chord(5.51,[33,45,60,67],.073,1.8,.23)
chord(7.07,[34,46,57,62,65],.065,1.95,.131)
chord(8.88,[36,48,55,62],.052,1.25,.115)
chord(10.1,[38,45,53,64],.045,1.81,.18)
chord(11.87,[41,48,55,64],.057,1.37,.091)
chord(13.398,[38,50,57,64,69],.073,2.64,.046)
# Start with a switch and ratchet teeth, then open to the full instrument
tick(.215,.271,.82,-.1)
strike(.238,1318,.063,.121,.38)
force(.225,.382,49,.13)
bell(.454,81,.074,.169,.081)
bell(.693,88,.056,.159,.25)
sweep(.83,.66,.064,-1,1.3,False)
bass(.561,26,.18,.53)
# Angle crossing drives the dry detents
for a,b,deg,amp in [(.2,.53,3,.09),(1.14,1.71,3.65,.12),(1.855,2.4,5.8,.12),(9.35,9.64,6,.075),(11.79,12.58,6.5,.134),(12.59,12.96,6.4,.167)]:
    ts=np.arange(a,b,.0005)
    vals=np.floor(np.array([dial_angle(u) for u in ts])/deg)
    for j,k in enumerate(np.flatnonzero(np.diff(vals)!=0)):
        tick(ts[k],amp*rng.uniform(.67,1.),rng.uniform(.86,1.24),-.38+.69*k/len(ts),.66)
sweep(2.079,.476,.181,1,.82)
force(2.206,.65,49,.212)
metal(2.207,.14,.08)
bell(2.218,74,.073,.51,-.21)
bell(2.581,81,.049,.323,.21)
for b,k,a,d in [(2.562,26,.224,.16),(2.939,38,.135,.119),(3.185,29,.264,.19),(3.564,33,.189,.103),(4.37,34,.166,.253),(5.564,33,.29,.38),(5.95,45,.147,.128),(6.18,33,.237,.166),(7.32,34,.179,.37),(7.92,41,.126,.161),(8.184,29,.236,.19),(8.575,36,.165,.132),(9.12,36,.15,.115)]:
    bass(b,k,a,d)
for b,a in [(2.69,.165),(3.067,.12),(3.69,.225),(4.18,.43),(5.55,.5),(6.445,.235),(7.161,.57),(7.68,.17),(8.18,.25),(8.69,.22)]:
    force(b,a,49,.184 if a>.38 else .103)
for j,b in enumerate([2.443,2.805,2.949,3.316,3.45,3.694,3.819,3.94,4.442,4.818,5.03,5.91,6.09,6.19,7.456,7.81,7.945,8.45,8.816,8.94]):
    hat(b,.016+.017*(j%3==0),.021+(j%5==0)*.029,(-1)**j*.4)
for b in [3.18,4.186,6.17,8.182]:
    metal(b,.136,.11)
sweep(4.089,.456,.173,-1,1.24)
tick(4.369,.17,.826,.36)
strike(4.458,1760,.037,.16,-.42)
tick(4.842,.097,1.3,-.4)
# Ring travel: progressively speed up and cross the stereo field
for j in range(11):
    q=j/10
    tick(4.96+.524*(1.-(1.-q)**1.56),.041+.033*q,.76+.73*q,-.58+q*.92,.59)
sweep(5.502,.64,.17,1,.68)
sweep(5.53,.27,.091,-1,1.52,False)
bell(5.298,76,.083,.195,-.1)
strike(5.513,554,.059,.239,.06)
# field accelerates and expands out into the part stack
t=t_(1.48)
p=132*t+54*t*t*t
put(5.405,sinep(p+.08*sinep(t*18))*np.sin(pi*t/1.48)**2,.029,np.sin(t*7)*.7,.7)
sweep(6.834,.504,.184,-1,.78)
sweep(6.985,.295,.086,1,1.42)
metal(7.074,.183,-.14)
strike(7.158,878,.062,.156,.29)
bell(7.192,77,.092,.319,.35)
bell(7.57,76,.068,.26,-.39)
bell(7.94,72,.063,.24,.29)
bell(8.19,69,.068,.26,-.1)
sweep(8.576,.88,.063,1,1.39,False)
# 7 successive latches
for j,b in enumerate([9.01,9.17,9.31,9.35,9.46,9.61,9.68]):
    pan=[-.45,-.57,-.31,.09,.27,.49,.04][j]
    sweep(b-.031,.181,.052,(-1)**j,.97)
    tick(b,.14+(j%3)*.029,.74+.091*j,pan)
    metal(b,.081 if j!=5 else .153,pan)
    strike(b+.009,721+j*131,.036,.044,pan)
sweep(9.685,.407,.136,1,.75)
force(9.724,.68,49,.13)
metal(9.725,.211,.054)
sweep(10.093,.29,.094,-1,1.23)
# The OLED answers, percussive sixteenths and sub
for i,k in enumerate([74,81,88]):
    bell(10.132+i*.092,k,.083,.14,-.31+i*.33)
for b,k,a,d in [(10.172,26,.27,.15),(10.437,38,.154,.087),(10.563,33,.202,.089),(10.815,29,.199,.111),(11.188,26,.31,.136),(11.441,38,.16,.098),(11.539,36,.188,.063),(11.681,33,.211,.114),(12.161,29,.235,.16),(12.41,41,.14,.068),(12.697,36,.243,.119),(12.821,38,.149,.097)]:
    bass(b,k,a,d)
for b,a in [(10.162,.38),(10.703,.26),(11.16,.4),(11.657,.36),(12.052,.268),(12.657,.36)]:
    force(b,a,49,.112)
for i in range(22):
    hat(10.186+.125*i,.031 if i%4==2 else .014,.016+.016*(i%4==2),(-1)**i*.32)
for b in [10.434,10.785,11.16,11.451,11.658,12.422,12.84]:
    metal(b,.121 if b<12 else .086,.21)
sweep(11.838,.28,.126,-1,1.01)
bell(12.18,81,.064,.174,-.25)
bell(12.542,84,.055,.122,.25)
sweep(13.268,.45,.19,1,.71)
sweep(13.369,.21,.101,-1,1.34,False)
# Ident: D - A - E, resolves into a long silent release
force(13.439,.64,48.94,.313)
bass(13.47,26,.233,.67)
metal(13.455,.135)
tick(13.581,.121,1.17,-.4)
bell(13.46,74,.108,.488,-.27)
bell(13.711,81,.082,.51,.17)
bell(14.075,88,.059,.55,.22)
strike(14.207,1174,.031,.244,.09)
sweep(14.479,.82,.045,-1,1.37,False)
# Convolution: short titanium room and diffused long high reflections
for j in [0,1]:
    t=t_(1.63)
    ir=air(t,368,6258)*np.exp(-t/.289)*(1-np.exp(-t/.021))
    ir[:915]=0;ir/=np.sqrt(np.sum(ir*ir))
    for delta,amp in [(.023,.26),(.041,.195),(.071,.151),(.097,.129)]:
        ir[int((delta+rng.uniform(-.005,.005))*sr)]+=amp
    m[:,j]+=.48*signal.fftconvolve(.71*send[:,j]+.45*send[:,1-j],ir)[:N]
t=t_(16)
m*=np.interp(t,[0,.06,14.83,15.33,15.93,16],[.012,1,1,.7,0,0])[:,None]
m=filt(m,29,'highpass')
m=filt(m,17760,'lowpass')
m=np.tanh(m*1.89)*.93
peak=np.max(abs(m))
wavfile.write(root/'work'/'original.wav',sr,(m*.883/peak).astype('f4'))
# Short-time log-frequency energy for the physical display / F0 to air band
f,tt,z=signal.stft(m.mean(axis=1),sr,nperseg=4800,noverlap=4400,nfft=8192)
amp=np.abs(z)
env=[]
for hz in np.geomspace(49,9220,38):
    bins=np.logical_and(f>hz/1.134-3,f<hz*1.134+3)
    a=np.sqrt(np.sum(amp[bins]**2,axis=0))
    k=np.percentile(a,98.2)+.0000001
    db=np.clip((20*np.log10(a/k+.0000001)+32)/32,0,1)
    env.append(db)
bars=ndimage.gaussian_filter(np.array(env).T,(3.17,.53))
np.save(root/'work'/'spectrum.npy',bars.astype('f4'))
print('stereo, 48 kHz | RMS',20*np.log10(np.sqrt(np.mean(m*m))),'| peak',peak,bars.shape)

