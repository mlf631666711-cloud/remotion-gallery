"""ECHO score and Foley. All oscillators, percussion and impulses are synthesized here."""
import numpy as np
from scipy import signal as sg, ndimage as ndi
from scipy.io import wavfile
pi=np.pi
tau=2*pi
sr=48000
B=60/128
L=int(30*sr)
rng=np.random.default_rng(641)
def secs(length):return np.arange(round(length*sr))/sr
def hz(midi):return 440*2**((midi-69)/12)
def filt(x,f,btype='lowpass',order=2):
    return sg.sosfilt(sg.butter(order,f,btype,fs=sr,output='sos'),x,axis=0)
def noise(t,lo=0,hi=16000):
    v=rng.normal(size=len(t))
    if lo>0:v=filt(v,lo,'highpass')
    v=filt(v,hi)
    return v/(1e-5+np.std(v))
def osc(freq,t,phase=0):
    p=tau*freq*t if np.isscalar(freq) else tau/sr*np.cumsum(freq)
    return np.sin(p+phase)
def fade(t,attack=.002,release=.03):
    x=np.minimum(1,np.minimum(t/attack,(t[-1]-t)/release))
    return x*x*(3-2*x)
def track():return np.zeros((L,2))
dr,bass,tones,fx,room,delay=map(lambda _:track(),range(6))
def add(buf,b,x):
    start=round(b*B*sr)%L
    first=min(len(x),L-start)
    buf[start:start+first]+=x[:first]
    if first<len(x):buf[:len(x)-first]+=x[first:]
def play(bus,b,v,level,pan=0,rev=0,tap=0):
    v=v[:,None]*level*np.sqrt(np.array([1.-pan,1.+pan]))
    add(bus,b,v)
    if rev>0:add(room,b,v*rev)
    if tap>0:add(delay,b,v*tap)
# Transients and percussion
kicks=[]
def kick(at,amp=1):
    t=secs(.45)
    p=46.25+106*np.exp(-t/.022)+225*np.exp(-t/.003)
    body=osc(p,t)*np.exp(-8.3*t)*fade(t,.0004,.104)
    click=noise(t,1050,6600)*.145*np.exp(-t/.0048)
    top=osc(p*2.003,t,.63)*.24*np.exp(-t/.071)
    v=np.tanh(1.32*body+top+click)
    play(dr,at,v*fade(t,.00027,.045),.84*amp)
    kicks.append((at,amp))
def rim(at,amp=1,pan=0):
    t=secs(.265)
    w=osc(206+157*np.exp(-t/.015),t)+osc(367,t)*.28
    snap=noise(t,970,9100)
    u=snap*np.exp(-t/.049)*.38
    for dt in [0,.008,.016,.028]:
        u+=.273*noise(t,1320,5100)*np.exp(-np.maximum(0,t-dt)/.009)*(t>dt)
    x=fade(t,.00052,.052)*np.tanh(w*np.exp(-t/.045)*.85+u)
    play(dr,at,x,.57*amp,pan,.305)
    play(dr,at+.029,u*fade(t),.173*amp,-.56,.16)
    play(dr,at+.054,u*fade(t),.152*amp,.61,.18)
def tick(at,amp=1,wide=0,pan=-.14):
    length=.036+.158*wide
    t=secs(length*3.3)
    metal=sum(osc(f,t,rng.uniform(0,6)) for f in [5160,6427,8319,9545,10324,13747])*.13
    x=(.64*noise(t,7600,14800)+metal)*np.exp(-t/(length*.47))*fade(t,.00064,length*.64)
    play(dr,at,x,.116*amp,pan,.13)
def clave(at,pitch,amp=.5,pan=-.1):
    t=secs(.17)
    p=hz(pitch)
    v=osc(p*(1.+np.exp(-t/.003)),t)+osc(2.72*p,t)*.39+.17*noise(t,300,6200)
    play(dr,at,v*fade(t,.0006,.013)*np.exp(-t/.024),.235*amp,pan,.31,.155)
# Resonant short analogue bass and tuned sub layer
def low(at,n,d=1.,amp=1,slide=0,bite=1.):
    t=secs(B*d+.072)
    f=hz(n)
    ph=tau/sr*np.cumsum(f*(1.+.072*np.exp(-t/.013))*(2**(slide/12))**np.exp(-t/.066))
    v=np.sin(ph)+.32*np.sin(2*ph-.72)+.146*np.sin(3*ph)
    v+=bite*np.exp(-t/.083)*(.32*np.sin(4*ph)+.205*np.sin(7*ph)+.12*np.sin(11*ph)+.094*np.sin(13*ph))
    v+=.085*np.sin(4.019*ph+1.74)
    x=np.tanh(v*1.38)*fade(t,.006,.099)*(.72+.28*np.exp(-t/.15))
    play(bass,at,x,.533*amp)
def chord(at,notes,d,amp=1,soft=False):
    t=secs(B*d+(.491 if soft else .254))
    a=.193 if soft else .012
    release=.56 if soft else .315
    for i,n in enumerate(notes):
        for sign in (-1,1):
            f=hz(n)*(1+sign*(.00174+i*.00033))
            ph=tau*f*t+sign*.084*np.sin(3.18*t+i)+rng.random()*tau
            x=np.sin(ph)+.342*np.sin(2*ph+.18)+.115*np.sin(3*ph+.37)
            if not soft:
                x+=np.exp(-t/.12)*(.319*np.sin(4*ph)+.157*np.sin(5*ph)+.091*np.sin(7*ph))
            x*=fade(t,a,release)*(.56+.44*np.exp(-t/.22))
            play(tones,at+.009*i,x,.066*amp,sign*(.54+.065*i),.361,.044 if soft else .127)
def glass(at,n,amp=1.,pan=0.,decay=.238,echo=.32,rev=.272,wood=0):
    f=hz(n)
    t=secs(decay*5.9+.065)
    p=tau*f*t+.167*(1-np.exp(-t/.007))
    env=np.exp(-t/decay)
    v=np.sin(p+(.19+.913*np.exp(-t/.076))*np.sin(2*p*1.0009))
    v+=.28*np.sin(2.005*p+.33)*env+.239*np.sin(3.004*p)*env**2
    v+=.111*np.sin((4.011+wood*1.36)*p)*np.exp(-t/.062)
    v+=.131*noise(t,1400,6200)*np.exp(-t/.0068)
    play(tones,at,v*env*fade(t,.00194,.055),.262*amp,pan,rev,echo)
def bell(at,n,amp,pan=0):
    t=secs(2.02);p=tau*hz(n)*t
    y=sum(a*np.exp(-t*rate)*np.sin(phase+p*harm) for a,rate,harm,phase in [(1,2.2,1,0),(.398,3.,2.002,.24),(.198,4.,3.989,1.),(.086,7.,5.203,1.91),(.094,14.,7.94,.1)])
    play(tones,at,y*fade(t,.003,.148),.131*amp,pan,.587,.29)
# Designed actions
def sweep(at,d,level,pan=0,breath=1,reverse=False):
    t=secs(d*B)
    u=t/t[-1]
    if reverse:u=1-u
    env=np.sin(pi*u)**1.43
    for side in [-1,1]:
        n=noise(t,480,3900)*.43+noise(t,2300,12000)*.16
        n+=noise(t,94,760)*.625+noise(t,28,134)*.24
        ph=tau*np.cumsum(101+(357*breath)*np.exp(-u*2.89))/sr
        sig=n*env+.18*np.sin(ph+side*.655)*env**2
        play(fx,at-d*.5,sig*fade(t,.01,.012),level/1.27,np.clip(pan+side*.47,-1,1),.215)
def jump(at,n,amp=1,pan=0,up=False):
    t=secs(.318);f=hz(n)
    curve=(.87+.63*(1.-np.exp(-14.*t))) if up else (1.+1.32*np.exp(-t/.032))
    p=np.cumsum(f*curve)*tau/sr
    x=(np.sin(p)+.247*np.sin(1.994*p)+.095*np.sin(3*p))+.14*noise(t,500,4100)*np.exp(-t/.006)
    play(fx,at,x*fade(t,.0014,.049)*np.exp(-t/.071),.286*amp,pan,.209,.155)
def pop(at,f,amp,pan):
    t=secs(.094)
    v=(osc(f*(1.+.57*np.exp(-t/.006)),t)+.21*noise(t,1900,8000))*np.exp(-t/.016)
    play(fx,at,v*fade(t,.0006,.02),amp,pan,.208)
def thump(at,amp=1.):
    t=secs(1.35)
    y=(.73*osc(44.6+49*np.exp(-t/.13),t)+.29*noise(t,32,122))*np.exp(-t/.326)
    y+=.38*noise(t,143,2650)*np.exp(-t/.138)
    play(fx,at,y*fade(t,.002,.182),.484*amp,0,.44)
def shimmer(at,d,notes,gain,reverse=0):
    t=secs(B*d);u=t/t[-1]
    for k,n in enumerate(notes):
        p=tau*hz(n)*t+.34*np.sin(t*6.19+k)+.61*np.sin(k+.8)*u
        x=np.sin(p)+.24*np.sin(p*2.001)+.153*np.sin(p*3.)
        x*=np.sin(u*pi)**1.39
        if reverse:x=x[::-1]
        play(fx,at,x,.071*gain,(-1.)**k*.68,.518,.19)

# Harmonic map in F sharp minor, with a four-note rising and falling signature
F=[54,57,61,68]
D=[50,57,61,64]
A=[52,57,61,71]
E=[52,56,59,66]
Bm=[47,54,57,61]
Cs=[49,56,59,65]
chords=[F,D,F,E,D,E,F,A,D,E,F,Bm,D,E,Cs,F]
roots=[30,38,30,28,26,28,30,33,26,28,30,35,26,28,37,30]
# Negative space at the head, tail and at the wire section
for k,notes in enumerate(chords):
    bar=4*k
    if k in (0,1,4,5,6,7,12,13,14,15):
        chord(bar,notes,[3.25,2.83,0,0,3.5,3.55,3.7,2.71,0,0,0,0,3.5,3.9,2.86,1.84][k],.724 if k!=14 else .433,True)
    if k in (2,3,6,7,8,9,10,11,12,13):
        chord(bar+.53,notes,.47,.88)
        chord(bar+1.756,notes,.264,.574)
        if k not in (7,13):chord(bar+2.999,[i+12 if j<2 else i for j,i in enumerate(notes)],.34,.7)
    root=roots[k]
    if k in (2,3,6,8,9,10,11,12):
        groove=[(0,.66,0,1.),(.756,.41,0,.724),(1.509,.292,12,.709),(2.,.585,0,.988),(2.76,.369,7,.63),(3.52,.388,0,.742)]
        if k in (3,9,11):
            groove=[(0,1.155,0,1.),(1.27,.21,7,.571),(1.533,.322,12,.79),(2.27,.684,0,.85),(3.26,.247,12,.79),(3.62,.278,7,.64)]
        for off,length,pitch,level in groove:low(bar+off,root+pitch,length,level,5 if off==0 else 0,1.28 if k>=8 else .9)
    if k in (4,5):low(bar,root,2.73,.664);low(bar+3.,root+12,.49,.48)
    if k in (1,7,13):
        low(bar,root if k!=1 else 26,1.17,.85,7)
        low(bar+1.5,root,.38,.72)
        low(bar+2.,root,.716,.791)
low(2.,30,1.49,.86,7)
low(56.,37,1.68,.67,12,.26)
low(58.25,37,.375,.525)
low(60.25,30,1.62,.935,7,.425)
# Drum arrangement
for m in [2,4,5.5,6.5,8,9.5,10,11.52,12,13,14.25,16,19.,20,22,23.5,24,25,26,27,28,29.5,30,32,33,34,35,36,37,38,39.5,40,41.5,42,43,44,45,46.25,47.5,48,49,50,51,52,53.5,54,56,58.25,60.25]:
    kick(m,.59 if m in (5.5,6.5,19.,23.5,30,39.5,47.5,58.25) else .965)
for m in [5,7,9,11,13,15,18,22,25,27,29,31,33,35,37,39,41,43,45,47,49,51,53,55,59.5]:
    rim(m+.012,.55 if m<8 or m in (18,22,31,55,59.5) else .842)
for m in [11.762,14.784,23.79,27.756,38.76,42.75,46.717,46.873,51.74,54.76]:
    rim(m,.279,-.26)
for i in range(4,56):
    if i in (7,16,17,18,19,30,31,39,47,55):continue
    tick(i+.511,.88 if 8<=i<15 or i>=24 else .526,wide=.329 if i%2==0 else .64,pan=-.25)
    if 8<=i<15 or i>=24:
        tick(i,.447,pan=.215)
        if i%4 in (2,3) or 32<=i<40:
            tick(i+.281,.389,pan=.47)
            tick(i+.778,.525,pan=.26)
for m in (7.26,15.1,30.51,39.037,47.05,55.2):
    for j in range(6):tick(m+.105*j,.26+.061*j,pan=.6-.236*j)
for m,n in [(4.76,66),(6.28,61),(8.764,73),(10.254,73),(11.26,68),(12.782,66),(14.772,59),(20.77,71),(22.75,73),(25.76,69),(27.25,68),(28.78,61),(33.77,69),(35.763,76),(36.77,71),(38.272,73),(40.276,69),(42.768,61),(44.772,66),(46.762,69),(50.25,66),(51.76,64),(53.75,59)]:
    clave(m,n,.616,.53*np.sin(m*4.16))
# The motif travels through the stereo field. Echo taps return on dotted eighths.
for d,n,a,p in [(0,78,1.,.46),(.5,73,.741,.23),(1.25,80,.536,.09),(2,69,.86,-.084),(3.5,73,.62,-.428),(4,78,1.,-.315),(4.761,76,.594,.29),(5.5,73,.758,.226),(6.5,69,.636,.1),(7,64,.48,0)]:
    glass(d,n,a,p,.205,.338)
def hook(at,notes,vol,up=0.):
    pattern=[0.,.52,.78,1.5,2.25,2.782,3.51]
    for j,(off,n) in enumerate(zip(pattern,notes)):
        if n:
            amp=[1.,.59,.668,.875,.707,.63,.83][j]*vol
            pan=.39*np.sin(at+.993*j)
            glass(at+off,n+up,amp,pan,.226 if j in (0,3,6) else .133,.216,.243)
for i,seq in [(8,[78,73,69,73,76,73,69]),(12,[80,76,71,73,76,71,68]),(24,[78,73,69,73,76,73,80]),(28,[81,76,73,71,69,0,0]),(32,[78,73,69,73,76,73,69]),(36,[80,76,71,80,83,80,76]),(40,[81,76,73,76,78,73,69]),(44,[83,78,73,71,73,78,76]),(48,[78,73,69,73,76,73,81]),(52,[80,76,71,73,0,76,0])]:
    hook(i,seq,1.02 if i>=32 else .912)
for i,n in enumerate([62,69,73,76,78,81,85,81,80,76,71,68,71,73,76,80]):
    at=16.+i*.502
    glass(at,n,.667+.209*(i%4==0),np.sin(i*.667)*.714,.23,.493,.39)
    if i%4==0:bell(at,n+12,.652)
    if i>9:glass(at+.273,n-12,.56,-.42,.14,.244)
for t,n in [(2,85),(8,90),(12,88),(22,83),(24,85),(28,88),(32,90),(40,85),(48,90),(50,85),(52,83)]:
    bell(t,n,.602,.269*np.cos(t))
# End signature and pickup
for t,n,amp,p in [(56.,73,.825,0),(56.78,68,.563,-.46),(57.52,65,.585,.49),(58.25,73,.842,.36),(59.,77,.837,.11),(59.51,80,.655,-.21),(60.25,78,1.08,.375),(61.25,85,.567,.37),(61.83,90,.324,.415)]:
    glass(t,n,amp,p,.318,.327,.415)
chord(60.25,[54,61,69,73],1.25,.775)
bell(60.25,78,.84,-.18)

# Camera Foley, discrete impacts and moving textures
jump(.233,64,.81,.52,True)
sweep(.62,1.,.071,.37,1,True)
for i in range(3):sweep(.93+.138*i,.538,.079,-.514+.28*i,.77)
sweep(1.88,1.32,.129,.13,.43)
thump(2,.61)
for t,n,amp in [(2,54,1.),(4,57,.884),(5.5,61,.751),(6.5,66,.667),(7.05,69,.35)]:
    jump(t,n,amp,.153*np.sin(t*2))
    for j in range(4):pop(t+.128+j*.105,hz(n+12+3*j),.065*amp/(1.+j*.42),(-1.)**j*.55)
shimmer(2.,4.8,[54,61,66,73],.54)
sweep(4.82,2.87,.067,-.286,.36)
sweep(7.91,1.94,.249,0,1.71,True)
thump(8,.856)
for i in range(95):
    at=8.19+rng.uniform(0.,7.25)
    pop(at,rng.choice([368,440,554,659,739,880,988,1109])*rng.uniform(.9,1.1),rng.uniform(.033,.122),rng.uniform(-.89,.89))
for at in [10.305,11.93,13.67,14.72]:
    sweep(at,1.24,.103,.28*np.sin(at),.787)
sweep(15.97,2.2,.189,-.035,1.76)
shimmer(15.28,3.33,[69,73,76,81,90],.49,1)
for i in range(20):
    t=i/20
    pop(16+.21*i,hz(66+7*np.sin(13.*t)),.049,.84*np.sin(13*t))
sweep(17.65,1.16,.086,-.328,2.23,True)
sweep(20.,1.88,.089,.212,1.44)
shimmer(20.,3.86,[68,71,76,80,85],.596)
sweep(21.82,1.64,.102,.066,2.82,True)
for i in range(11):pop(20.31+.14*i,hz([56,59,64,68,71,76,80,83,88,92,95][i]),.092,.61*np.cos(i*1.1))
sweep(23.82,1.48,.145,0,1.83,True)
thump(24,.578)
sweep(25.38,1.19,.113,-.45,1.08)
sweep(27.48,1.55,.173,.4,.672)
sweep(29.,1.26,.074,-.25,1.87)
shimmer(29.15,2.85,[64,69,73,81,88],.646,1)
for at,amp in [(31.63,.152),(32,.176),(34,.143),(36,.12),(38.05,.146),(39.86,.161)]:
    sweep(at,1.44,amp,.17*np.cos(at*2),1.08,True)
thump(32,.887)
thump(40,.597)
# Accelerating frame passes
for i in range(31):
    x=i/31
    at=31.08+9.166*(.76*x+.24*x**.598)
    p=np.sin(i*1.06)*.756
    t=secs(.151)
    env=np.sin(pi*t/t[-1])**2
    f=692.+314*np.cos(i*1.163)
    y=(.6*noise(t,170,2600)+.113*osc(f*(1.47-t*5.37),t))*env
    play(fx,at,y,.098,p,.24)
sweep(41.42,1.73,.165,-.21,.774)
# Individual cards, ratchet flutters, aperture
for off,total,N in [(41.29,2.182,29),(44.01,3.48,36),(48.,2.134,26),(51.18,2.8,36),(56.54,2.472,19)]:
    for k in range(N):
        v=k/N
        at=off+total*(.21*v+.79*(1-(1-v)**1.51))
        t=secs(.055)
        f=rng.uniform(620,1260)
        y=(noise(t,870,5980)*.412+.66*osc(f*(1+.43*np.exp(-t/.003)),t)+.42*osc(f*2.71,t))
        y*=np.exp(-t/.009)*fade(t,.00043,.014)
        play(fx,at,y,(.055+.094*np.sin(pi*v))*rng.uniform(.78,1.),.68*np.cos(v*6.28+off),.161)
for at in [43.838,45.534,47.795,49.86,51.58,53.56,54.985]:
    sweep(at,1.63,.116,.315*np.sin(at*1.617),.714,True)
shimmer(47.66,4.45,[62,69,73,78,85],.485)
thump(48,.746)
sweep(55.46,1.85,.166,0,.61)
jump(56.,61,.884,0,True)
sweep(57.83,1.68,.119,.089,1.07)
sweep(60.1,1.143,.095,.318,.95,True)
for at,n,a in [(58.25,61,.847),(60.25,54,1.),(61.25,61,.611),(61.83,66,.479)]:jump(at,n,a,.51)
sweep(63.907,1.162,.073,.151,1.43,True)
# Stereo sends, diffuse room and tempo ducking. Wrap every tail into the head.
def roll(x,beats):return np.roll(x,round(beats*sr*B),axis=0)
taps=track()
delay=filt(filt(delay,395,'highpass'),5580)
for n in range(1,6):
    taps+=roll(delay[:,::-1] if n%2 else delay,.75*n)*(.497**(n-1))*np.array([.46,1.] if n%2 else [1.,.46])
room+=.326*taps
verb=track()
u=secs(2.92)
for ch in range(2):
    h=noise(u,386,5200)*np.exp(-u/.425)*(1.-np.exp(-u/.024))
    h+=noise(u,2100,10500)*np.exp(-u/.184)*.75
    h*=fade(u,.023,.29)
    h*=.785/np.linalg.norm(h)
    for m,a in ((.033,.26),(.072,.173),(.097,.102)):
        h[int(sr*(m+rng.random()*.019))]+=a
    wet=sg.fftconvolve(.73*room[:,ch]+.27*room[:,1-ch],h)
    verb[:,ch]=wet[:L];verb[:len(wet)-L,ch]+=wet[L:]
verb=filt(filt(verb,262,'highpass'),7410)
duck=np.ones(L)
for at,level in kicks:
    start=round(at*sr*B)
    t=secs(.364)
    h=1.-.716*level*np.exp(-t/.117)
    duck[start:start+len(h)]=np.minimum(duck[start:start+len(h)],h)
duck=ndi.uniform_filter1d(duck,768,mode='wrap')[:,None]
mix=.996*dr+.872*bass*duck+tones*(.456+.544*duck)+fx*.868+(taps*.913+verb*.84)*(.285+.715*duck)
# Gentle bus compression with a small amount of soft saturation and lookahead
def periodic_filter(x,hz_,kind):
    return filt(np.vstack((x[-sr:],x)),hz_,kind)[sr:]
mix=periodic_filter(mix,29,'highpass')
mix+=.115*periodic_filter(mix,3150,'highpass')
mid=mix.mean(axis=1,keepdims=True)
mix=mid+(mix-mid)*1.228
beat=np.arange(L)/(B*sr)
shape=np.interp(beat,[0.,.75,1.94,2.15,6.,7.08,8.,15.,16.,18.5,22.,24.,29.,30.8,32.,43.,48.,52.,55.78,56.,57.,60.21,60.32,62.12,63.67,64.],[.825,.79,.8,1.,.92,.81,1.,1.,.836,.737,.88,1.,1.,.804,1.15,1.05,1.117,1.,.83,.842,.77,.807,1.,.816,.74,.825])
mix*=shape[:,None]
for name,x in zip(['perc','bass','tonal','foley','early','late','sum'],[dr,bass,tones,fx,taps,verb,mix]):
    print(name,round(np.std(x),4),round(float(abs(x).max()),4))
power=np.mean(mix**2,axis=1)
env=np.sqrt(np.maximum(1.e-6,ndi.uniform_filter1d(power,5760,mode='wrap')))
gr=ndi.uniform_filter1d(np.minimum(1.,(.31/env)**.205),1872,mode='wrap')
mix*=gr[:,None]
mix=np.tanh(mix*.842)
mix*=.884
peak=ndi.maximum_filter1d(np.max(abs(mix),axis=1),1681,mode='wrap')
limit=ndi.uniform_filter1d(np.minimum(1.,.846/np.maximum(.01,peak)),1561,mode='wrap')
mix*=limit[:,None]
print('levels dB',20*np.log10(np.max(abs(mix))),20*np.log10(np.std(mix)))
print('stereo corr',np.corrcoef(mix.T)[0,1])
print('dB RMS per bar',np.round(20*np.log10(np.std(mix.reshape(16,-1),axis=1)),2))
print('seam vs max sample change',mix[-1]-mix[0],np.max(abs(np.diff(mix,axis=0))))
wavfile.write('work/mix.wav',sr,np.asarray(mix*2147483647,np.int32))


