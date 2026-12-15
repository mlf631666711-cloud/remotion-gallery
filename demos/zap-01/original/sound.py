"""ZAP! · 120 bpm, 15 bars, original break, clav, brass, bass, paper and foley."""
import numpy as np, scipy.signal as sig
from scipy.io.wavfile import write
from pathlib import Path
R=48000
out=Path(__file__).resolve().parent
rng=np.random.default_rng(143)
pi=np.pi
def tline(d):return np.arange(int(d*R))/R
def note(i):return 440*2**((i-69)/12)
def filt(x,f,m='low',n=2):return sig.sosfilt(sig.butter(n,f,btype=m,fs=R,output='sos'),x)
def band(x,f,q):return sig.lfilter(*sig.iirpeak(f,q,fs=R),x)
def norm(x):return x/(1e-6+np.max(np.abs(x)))
def noise(t):return rng.standard_normal(len(t))
def osc(p):return np.sin(2*pi*p)
def shape(t,t0,d,attack=.002,rel=.045):
    return np.clip((t-t0)/attack,0,1)*np.exp(-np.maximum(0,t-t0-d)/rel)
def sw(x):return x+.0065 if int(round(x*8))%2 else x
N=int(R*30)
dr=np.zeros((N,2));music=dr.copy();fx=dr.copy();wet=dr.copy()
def mix(dst,x,start,g=1,p=0,echo=.0):
    s=int(start*R);a=max(0,s);b=min(N,s+len(x))
    if b<=a:return
    y=(x[a-s:b-s]*g)[:,None]*np.sqrt([1-p,1+p])
    dst[a:b]+=y
    if echo:wet[a:b]+=y*echo
def kick(v=1):
    t=tline(.53)
    p=46.2*t+2.27*(1-np.exp(-t/.036))+.51*(1-np.exp(-t/.003))
    y=osc(p)*np.exp(-t/.136)+.23*osc(98*t+1.7*(1-np.exp(-t/.026)))*np.exp(-t/.069)
    y+=.2*noise(t)*np.exp(-t/.004)+.2*osc(2100*t+5*(1-np.exp(-t/.001)))*np.exp(-t/.008)
    return filt(np.tanh(1.65*v*y)*np.clip(t/.00045,0,1),6100)
def snare():
    t=tline(.46);toff=t+rng.uniform(-.00021,.00021)
    a=.86*osc(185*toff+.87*(1-np.exp(-t/.014)))*np.exp(-t/.062)+.28*osc(321*t+.34)*np.exp(-t/.045)
    s=filt(noise(t),[1050,12100],'band')
    a+=s*.83*np.exp(-t/.076)+.45*filt(noise(t),[2500,6800],'band')*np.exp(-t/.025)
    return np.tanh(a*1.67)*np.clip(t/.00085,0,1)
def clap():
    t=tline(.34);g=sum((t>=i)*np.exp(-(t-i)/.006) for i in [0,.009,.016,.029])
    q=filt(noise(t),[774,4100],'band');return np.tanh(q*2.9*(g+.52*np.exp(-t/.102)))
def hat(long=0):
    t=tline(.35 if long else .16);k=[671,767,992,1131,1581,2470]
    x=sum(np.sign(osc(i*t)) for i in k)
    m=filt(.28*x+.6*noise(t),[6300,16100],'band',3)
    return np.tanh(1.33*m)*(.34*np.exp(-t/.007)+.69*np.exp(-t/(.017+.064*long)))*np.clip(t/.00075,0,1)
def crash():
    t=tline(1.18);x=filt(noise(t),[4300,17400],'band')
    return np.tanh(x+.45*hatBank(t))*(1-np.exp(-t/.002))*np.exp(-t/.28)
def hatBank(t):
    return sum(osc((freq+rng.uniform(-21,21))*t+.42*osc(43*t)) for freq in [4622,7253,10704,13060])*.38
def tom(m):
    t=tline(.26);p=m*t+1.2*(1-np.exp(-t/.023))
    return (.72*osc(p)+.33*osc(p*1.56)+.24*osc(p*2.1)+noise(t)*.33*np.exp(-t/.009))*np.exp(-t/.057)
kicks=[[0,3,6,10,11,14],[0,3,7,10,14],[0,2,6,9,11,14],[0,3,6,7,10,12,13.5],[0,4,6,7,10,14],[0,3,6,9,11,13.5],[0,2,4,6,9,10,11,14],[0,3,6,8,12]]
order=[1,0,2,1,0,3,4,2,1,5,6,2,6,3,7]
kicks=[kicks[n][:] for n in order]
kicks[0]=[4,6,9,11,13,14.5]
kicks[2]=[0,3,5.5,7,10,13,14.5]
kicks[7]=[0,3,7,10,14]
kicks[8]=[0,2,5.5,7,10,14]
kicks[9]=[0,3,6,7,8,11,12,14]
kicks[11]=[0,3,4,7,10,11,14.5]
kicks[13]=[0,2,5.5,7,12,14]
kicks[14]=[0,3,6,8]
for j in range(15):
    base=j*2
    for i in kicks[j]:
        at=sw(base+i*.125)
        mix(dr,kick(),at,.92 if i in (0,4,8,12) else (.69 if i in (3,7,11) else .83))
    for i in (4,12):
        if (j,i) in [(0,4),(6,4),(5,12),(7,4),(14,12)]:continue
        sec=base+i*.125
        mix(dr,snare(),sec,.58,0,.23)
        mix(dr,clap(),sec-.008,.31,-.19,.36)
        mix(dr,clap(),sec+.001,.25,.27,.3)
    for i in ([3.35,7,9.5,15] if j in (0,2,5) else [2.5,6.5,10,14.5]):
        if j in [0,6,7,13,14] or (j==5 and i>10):continue
        mix(dr,snare(),sw(base+i*.125),.119 if i!=15 else .17,-.19,.1)
    for i in range(16):
        if (j==0 and i<6) or (j==6 and i<4) or (j==5 and i>=13) or (j==7 and i%2) or (j==14 and i>=8) or (j==13 and i>8 and i<12):continue
        at=sw(base+i*.125)+rng.normal(0,.0014)
        vol=[.23,.088,.17,.113,.178,.094,.216,.072,.205,.098,.17,.138,.232,.067,.235,.089][i]
        mix(dr,hat(i in (6,14)),at,vol*rng.uniform(.86,1.1),-.145 if i%2 else .19,.067)
        if i%2:mix(dr,hat(0),at+.013,.055,.58)
    if j in [1,2,4,8,9,10,11,12,14]:mix(dr,crash(),base,.197,.19,.22)
    for a,m in [(1,714),(5,481),(7,421),(10,691),(11,567),(15,354)]:
        if j in [0,6,7,13,14] or (j==5 and a>=12):continue
        mix(dr,tom(m),sw(base+a*.125),.103 if a!=7 else .141,-.47 if a%3 else .48,.24)
for i,sec in enumerate([1.749,1.87,1.935,3.81,3.875,3.945,6.74,6.871,7.73,7.803,7.875,7.942,11.5,11.624,11.69,15.75,15.872,17.75,17.875,17.945,19.57,19.63,19.75,19.875,21.66,21.75,21.81,21.941,23.75,23.87,23.935,25.625,25.751,25.815,25.88,25.945,27.376,27.442,28.744,28.873,28.94]):
    mix(dr,snare() if i%4<2 else tom([231,194,166,124][i%4]),sec,.23+.05*(i%4),-.45+i%4*.29,.17)
def bass(m,d,slide=0):
    t=tline(d+.12)
    bend=.031*np.exp(-t/.019)+slide/12*np.clip((t-d+.084)/.077,0,1)**2
    p=note(m)*np.cumsum(2**bend)/R
    a=osc(p)+.46*osc(p*2+.117)*np.exp(-t/.21)+.28*osc(p*3-.18)*np.exp(-t/.128)
    a+=sum(.8/i*osc(p*(i+.003*i)+.117)*np.exp(-t/(.032+.2/i)) for i in range(4,15))
    a+=.16*filt(noise(t),1300)*np.exp(-t/.006)
    return filt(np.tanh(1.52*a)*shape(t,0,d,.002,.017)*np.exp(-t/.59),2900)
# 16th-based bass lines in F minor. d = fraction of a beat at sixteenth resolution.
patterns=[
[(0,29,2.45),(3,41,1),(5.5,39,.45),(6,29,1.9),(9,36,.6),(10,39,1.45),(12.6,41,.56),(14,36,1.5,-5)],
[(0,29,1.8),(2,36,.66),(3,41,1.2),(6,39,.67),(7,41,2.3),(10,32,1.64),(13,34,.7),(14,36,1.64,6)],
[(0,34,1.6),(2,46,1.23),(5,41,.6),(6,34,2.23),(9,32,1.5),(11,29,1.24),(13.5,41,.5),(14,39,1.68,-3)],
[(0,29,2.6),(3,41,.7),(5,36,.55),(6,39,.7),(7,41,2.6),(10,29,1.61,12),(12,29,1.16,-3)],
[(4,29,1.8),(6,41,1.0),(7.5,36,.6),(8.5,39,.5),(10,41,2.43),(14,36,1.48)],
[(0,34,2.4),(3,46,1.12),(5.5,44,.5),(6,34,1.66),(9,32,.77),(11,29,1.1),(13,36,.89),(14,39,1.52,3)],
[(0,29,.96),(2,29,1.24),(4,41,.91),(6,29,2.12),(9,36,.65),(10,39,.6),(11,41,1.52),(14,34,1.48,7)],
[(0,29,2.5),(3,41,1.),(5,39,.66),(6,41,1.62),(8,29,2.3),(12,29,2.97)]]
patterns=[patterns[n] for n in order]
patterns[0]=[(4,29,1.62),(6,41,1.),(9,29,1.6),(11,36,1.37),(13,39,.9),(14.5,41,1.1,-8)]
patterns[2]=[(0,34,2.9),(3,41,.7),(5.5,44,1.1),(7,46,1.18),(10,34,1.3),(13,32,.93),(14.5,31,1.21,-2)]
patterns[7]=[(0,32,2.78),(3,44,1.6),(7,39,2),(10,32,2.88),(14,36,1.34)]
patterns[9]=[(0,34,2.25),(3,46,.93),(6,41,.62),(7,44,.77),(8,34,1.3),(11,32,.71),(12,36,1.8),(14,39,1.27,6)]
patterns[11]=[(0,34,2.36),(3,46,.7),(4,32,2.5),(7,44,1.77),(10,36,.81),(11,41,2.1),(14.5,36,1.1)]
patterns[13]=[(0,29,1.2),(2,41,1.09),(5.5,39,.85),(7,36,2.16,-9),(12,29,1.5),(14,41,.87)]
patterns[14]=[(0,29,2.2),(3,41,1.),(6,39,.88),(8,29,4.7)]
for j,bar in enumerate(patterns):
    for i,m,d,*bend in bar:mix(music,bass(m,d*.125,*bend),sw(2*j+i*.125),.504 if m<38 else .439)
def clav(notes,d):
    t=tline(d+.137)
    a=np.zeros_like(t)
    for m in notes:
        f=note(m)*rng.uniform(.995,1.005)
        p=f*t+.036*osc(4.4*t)
        a+=sum(osc(i*p*rng.uniform(.998,1.002)+rng.uniform(0,.3))*np.exp(-t/(.08+.36/i))/np.sqrt(i) for i in range(1,9))
    a=filt(a,270,'high')
    wah=900+1740*np.exp(-t/.083)
    y=np.zeros_like(a);z=np.zeros_like(a);k=2*np.sin(pi*wah/R)
    for i in range(1,len(a)):
        y[i]=y[i-1]+k[i]*z[i-1];z[i]=z[i-1]+k[i]*(a[i]-y[i]-.34*z[i-1])
    return norm(np.tanh((y+.55*a)*.18)*shape(t,0,d,attack=.001,rel=.022))
def brass(m,d,high=0):
    t=tline(d+.27)
    a=0.
    for cents in [-.072,.05]:
        f=note(m+cents)
        p=f*t-.022*f*(1-np.exp(-t/.037))*.116+.014*osc(5*t)
        a+=sum(osc(i*p)*(.82+.18*np.exp(-t/.13))/(i**.86) for i in range(1,13))
    a=filt(a,2800+300*high)
    return norm(a*shape(t,0,d,.018,.056)*(.64+.36*np.exp(-t/.19)))
chords=[[56,60,63,67],[55,58,62,65],[56,60,62,65],[57,60,63,67]]
for j in range(15):
    for i,n,d in [(1.5,0,.063),(3,0,.079),(6,0,.135),(8.5,0,.048),(10,1,.092),(11.5,1,.05),(14,0,.13),(15.5,1,.046)]:
        if (j==0 and i<5) or (j==5 and i>=12) or (j==6 and i<6) or j==7 or (j==13 and i>=7) or (j==14 and i>8):continue
        key=(2-n if j in [2,4,9,11] else n)
        mix(music,clav(chords[key],d),sw(j*2+i*.125),.244 if d>.061 else .164,(-.344 if n==0 else .31),.29)
horns=[
[(0,65,1.7),(6,68,1),(10,72,1.5),(14,70,1)],
[(0,68,2.8),(9,63,1),(11,65,1.52),(14,60,1.05)],
[(0,65,2.1),(4,68,1),(6,70,2),(12,72,.84),(14,75,1.36)],
[(0,72,2),(6,68,.81),(7,65,1.6),(10,63,1.3)],
[(4,77,1.62),(7,75,.82),(10,72,1.89),(14,70,1)],
[(0,70,2.2),(6,68,1),(9,65,.92),(11,63,.84),(14,60,.9)],
[(0,65,1.2),(2,68,.81),(4,70,.88),(6,72,1.87),(10,75,.98),(14,72,1.03)],
[(0,77,2.6),(6,75,1.14),(8,72,1.68),(12,65,2.32)]]
horns=[horns[n] for n in order]
horns[0]=[(6,60,.72),(10,63,.95),(12,65,1.41),(14,68,1.05)]
horns[2]=[(0,70,2.78),(5,65,.63),(7,68,1.5),(10,70,1.87),(14,63,.9)]
horns[7]=[]
horns[8]=[(0,68,2.94),(5,72,1.49),(7,70,1.2),(10,68,2.93),(14,65,.98)]
horns[9]=[(0,65,1.1),(6,68,.84),(7,70,.8),(8,72,1.2),(12,75,1.33),(14,72,1.)]
horns[11]=[(0,65,1.8),(4,68,1.23),(7,70,.98),(11,72,2.12),(14,75,.86)]
horns[13]=[(0,68,1.52),(2,65,1.26),(6,60,.93),(12,72,1.56),(14,75,1.31)]
horns[14]=[(0,77,1.77),(3,75,.87),(6,72,.72),(8,65,2.21)]
for j,part in enumerate(horns):
    for i,m,d in part:
        for j0,delta in enumerate([0,-12,-5 if m in (65,70,72,77) else -3]):
            mix(music,brass(m+delta,d*.116),sw(j*2+i*.125)+j0*.003,[.178,.157,.104][j0],[.12,-.20,.4][j0],.31)
def rip(sec,d,g):
    t=tline(d)
    rough=filt(noise(t),[888,9060],'band')*.6+filt(noise(t),[185,1410],'band')*.54
    small=abs(filt(noise(t),72));r=rough*(.25+12*small)*np.sin(pi*t/d)**.515
    mix(fx,norm(r),sec,g,-.28,.16)
    mix(fx,norm(r[::-1]),sec+.018,g*.55,.45,.127)
def whoosh(sec,d,g,down=False):
    t=tline(d);u=t/d
    q=noise(t);z=filt(q,1420)+filt(q,[2100,3600],'band')*u*u+.25*filt(q,282)
    z=z*(u**1.8)*np.clip((1-u)*22,0,1)
    mix(fx,norm(z[::-1] if down else z),sec-d,g,.39 if down else -.31,.25)
def scratch(sec,d,k):
    t=tline(d);u=t/d
    p=np.cumsum((.58+.5*np.sin(u*pi*k)+.62*np.cos(u*pi*(k-.6)))*222)/R
    src=sig.sawtooth(2*pi*p,.18)+.27*noise(t)
    y=band(src,960,2)*1.8+band(src,1690,4)+.3*band(src,2510,3)
    mix(fx,np.tanh(y*2.55)*np.sin(pi*u)**.35*np.clip(.49+2.5*osc(u*3.13),0,1),sec,.21,.089,.21)
for t,d,v in [(1.814,.186,.27),(3.8,.22,.36),(6.857,.164,.41),(7.835,.191,.34),(8.908,.18,.34),(10.31,.238,.46),(11.845,.146,.36),(13.79,.236,.38),(15.84,.164,.35),(17.815,.21,.4),(18.83,.192,.45),(19.843,.171,.42),(21.34,.20,.368),(21.91,.152,.39),(23.79,.21,.38),(25.84,.179,.34),(27.28,.24,.432),(28.14,.146,.26)]:rip(t,d,v)
for t in [.495,1.95,3.,4.,5.5,6.93,7.93,8.98,10.51,12.,12.51,13.,14.,15.71,16.,18.,19.,19.5,20.,21.53,22.,23.6,24.,25.5,26.,27.5,28.,29.]:whoosh(t,.27 if t in (4.,20.,24.,27.5) else .162,.40)
for t,d,k in [(.453,.499,4),(2.038,.397,4),(4.67,.334,2),(6.01,.336,2),(8.051,.321,3),(9.69,.418,3),(17.977,.443,5),(19.35,.43,3),(20.65,.52,3),(21.56,.394,4),(23.225,.41,3),(25.37,.406,3),(26.23,.555,3)]:scratch(t,d,k)
# Metal ring and seal snap. Hiss and unpitched bubbles.
for sec,f in [(2.,940),(12.172,1688),(12.247,2207),(12.272,1524),(12.497,899)]:
    t=tline(.2)
    y=sum(osc(t*f*j)*np.exp(-t*42*j**.6) for j in [1,1.022,1.46,2.71,3.12])+noise(t)*np.exp(-t/.007)
    mix(fx,norm(y),sec,.55,0,.22)
t=tline(1.81)
hiss=(filt(noise(t),[3300,13580],'band')+.24*noise(t))*np.exp(-t/.397)
mix(fx,hiss,12.245,.112,.16,.18)
mix(fx,hiss[::-1]*.62,10.6,.06,-.45,.1)
for i in range(129):
    t=tline(.052);f=rng.uniform(1146,5200)
    mix(fx,osc(f*t+f*4.68*t*t)*np.exp(-t/.006),rng.uniform(12.252,13.75),rng.uniform(.018,.072),rng.uniform(-.89,.89),.096)
for sec in [8.12,8.25,8.378,12.26,12.51,12.69,12.743,12.883,13.,13.119,13.251,13.43,13.68,16.,16.22,22.125,22.5,22.675,22.92,23.41,27.82]:
    t=tline(.117);p=t*rng.uniform(197,375)+t*t*2663
    mix(fx,osc(p)*np.exp(-t/.021),sec,.236,rng.uniform(-.6,.6),.243)
# Stylus on vinyl, the deck spinning up and the two rhythmic stops.
for sec in [0.,26.]:
    t=tline(1.9)
    mix(fx,filt(noise(t),[410.,7900.],'band')*.008*np.sin(pi*t/1.9),sec,.86)
    for _ in range(75):
        u=tline(.011)
        mix(fx,noise(u)*np.exp(-u*945),sec+rng.uniform(0.,1.69),rng.uniform(.038,.121),rng.uniform(-.68,.68))
for sec in [.024,.481,26.,26.946,27.354]:
    t=tline(.173)
    mix(fx,(osc(920*t+osc(66*t))+osc(1840*t)+noise(t))*.29*np.exp(-t/.009)+osc(81*t+.56*(1-np.exp(-t/.02)))*np.exp(-t/.042),sec,.488,.22,.127)
t=tline(.77);u=t/.77
p=np.cumsum(126*(1-u)**1.9)/R
mix(fx,(osc(p)+osc(2*p)*.45+.229*osc(9*p))*.55*np.sin(pi*u),26.36,.61,-.05,.22)
# A long wet pour, resonating body, small ice collisions, large crack then tiny bubbles.
t=tline(1.93)
y=filt(noise(t),[370.,5200.],'band')*.106+band(noise(t),980.,6)*.21+band(noise(t),326.,4)*.21
mix(fx,y*shape(t,.008,1.52,.09,.11)*(.78+.19*osc(8*t)+.08*osc(19*t)),13.962,.94,0.,.13)
for _ in range(520):
    sec=rng.uniform(14.01,15.888);f=220+290*(sec-14)+rng.lognormal(6.23,.74)
    t=tline(.058)
    mix(fx,osc(f*t+f*5.5*t*t)*np.exp(-t/.0077),sec,rng.uniform(.023,.088),rng.uniform(-.28,.35),.08)
for sec,freq in [(14.048,1830),(14.178,1492),(14.37,2710),(14.953,2210),(15.078,1760),(15.142,2445),(15.55,1911),(15.754,2131),(15.821,2820),(16.113,2210),(16.67,1844)]:
    t=tline(.241)
    y=sum(osc(freq*t*j)*np.exp(-t*(27+6*j)) for j in [1.0,1.004,1.563,2.62])
    mix(fx,y+noise(t)*np.exp(-t/.0031),sec,.117,rng.uniform(-.28,.52),.31)
# A shared F-minor stinger leaves a real decay on the final frame.
mix(dr,crash(),29.,.215,.11,.47)
mix(dr,snare(),29.001,.48,-.08,.51)
for i,m in enumerate([53,60,65,68,72,77]):
    mix(music,brass(m,.185),29.+.002*i,.145,(i-2.5)*.18,.63)
mix(fx,hat(.84),29.02,.21,-.1,.33)
# Shared short bright studio and 3/16 stereo return
amb=np.zeros_like(dr)
for i in (0,1):
    t=tline(.44);h=np.exp(-t/.097)*filt(noise(t),4892)*np.clip((t-.015)*265,0,1)
    h/=np.linalg.norm(h)
    amb[:,i]=sig.fftconvolve(wet[:,i]+wet[:,1-i]*.31,h)[:N]*.43
    for dt,g in [(.188,.311),(.374,.22)]:
        n=int(dt*R);amb[n:,i]+=wet[:-n,1-i]*g
env=np.zeros(N)
for j in range(15):
    for s in kicks[j]:
        t=tline(.27);i=round((j*2+.125*s)*R)
        env[i:i+len(t)]=np.maximum(env[i:i+len(t)],np.exp(-t/.077))
# Groove changes across the needle drop, pour and record brake
curve=np.interp(np.arange(N)/R,[0,.48,.62,1.89,2,11.805,11.93,12.43,12.5,13.97,14.05,15.55,15.98,26.62,26.936,27.417,27.5,30],[.12,.22,.62,.8,1,1,.19,.19,1,1,.42,.48,1,1,.059,.059,1,1])
stereo=(dr+music*(1-.31*env[:,None]))*curve[:,None]+fx+amb
stereo=sig.sosfilt(sig.butter(2,31,fs=R,btype='high',output='sos'),stereo,axis=0)
stereo=.904*np.tanh(.708*stereo)*np.minimum(1,np.arange(N)[::-1,None]/(R*.129))**1.4
print('Stereo bus',np.max(abs(stereo)),np.sqrt(np.mean(stereo**2)))
write(out/'art'/'ZAP-30.wav',R,np.int16(stereo*32766))
