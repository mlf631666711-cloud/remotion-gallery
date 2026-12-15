"""A little cup of sun  |  24 s, 120 bpm  |  time in 12 Hz exposures.
Run from the top level of the project. Output -- 48k stereo mix and stems.
"""
from ear import *
from scipy.io import wavfile
from math import sin,pi,sqrt
from functools import lru_cache
import random
rate=48000; length=24; F=rate//12
rng=np.random.default_rng(126);random.seed(58)
U=random.uniform;out=Path('sound');out.mkdir(exist_ok=True)
empty=lambda:np.zeros((rate*length,2),'d')
xylo,strings,drums,props,machine=[empty()for i in range(5)]
def lvl(a):
    return np.sqrt((a**2).mean())
def db(a):
    return 20*np.log10(a+1e-12)
def unit(a):return a/(np.max(abs(a))+1e-12)
def bp(a,low=30,hi=16900):
    return sf.sosfilt(sf.butter(2,[low,hi],btype='bandpass',fs=rate,output='sos'),a,axis=0)
def change(a,speed):
    if speed==1:return a.copy()
    n=int(round(len(a)/speed))
    if n<64:return a.copy()
    if a.ndim==2:return np.stack([change(q,speed)for q in a.T],axis=-1)
    grid=np.arange(len(a))
    return np.interp(np.arange(n)*speed,grid,a)
def taper(a,up=.002,down=.038):
    u=min(len(a),int(up*rate));v=min(len(a),int(down*rate))
    a=a.copy();x=np.sin(np.linspace(0,pi/2,u))**2;y=np.cos(np.linspace(0,pi/2,v))**2
    if a.ndim==2:x=x[:,None];y=y[:,None]
    if u:a[:u]*=x
    if v:a[-v:]*=y
    return a
def put(bus,frame,a,v,pan=0,width=.63):
    if a.ndim==1:a=np.stack((a,a),axis=1)
    elif width!=1:a=a.mean(axis=1)[:,None]*(1-width)+a*width
    l,r=np.sqrt([1-pan,1+pan])
    i=round(F*frame);j=min(len(a)+i,len(bus))
    bus[max(0,i):j]+=a[max(-i,0):j-i]*[v*l,v*r]
@lru_cache(None)
def asset(n):return read(pathfor(n))
def trim(n,a,b):return asset(n)[int(a*rate):int(b*rate)].copy()
def pitch(m):return 440*2**((m-69)/12)
def tone(m,fr,v,k,pan=0,dur=1):
    base,f0,start,end,gain,cut,lo,hi={
        'x':(374700,1053.,0,1.05,.89,.85,205,8500),
        'm':(373580,524.1,.002,2.,.8,.88,103,6200),
        'b':(373053,65.4,.004,2.08,1.,1.5,38,2900),
        'u':(818111,263.25,.016,1.1,.96,1.,130,5200)
    }[k]
    src=trim(base,start,end)
    a=change(src,pitch(m)/f0*U(.998,1.002))
    a=unit(bp(a,lo,hi))
    t=np.arange(len(a))/rate
    a*=np.exp(-t/cut)[:,None]
    a=taper(a[:int(rate*dur)],.0007,min(.25,dur*.46))
    put(xylo if k in 'xm' else strings,fr,a,v*gain,pan,.48 if k!='b' else .18)
def wood(m,f,v=.92,pan=None):
    if pan==None:pan=np.clip(.017*(m-73)-.095,-.41,.21)
    tone(m,f,v*.134,'x',pan,.703)
    tone(m,f+.018,v*.082,'m',pan-.034,.762)
def bass(m,f,v=1,ln=.786):tone(m,f,v*.133,'b',-.037,ln)
def guitar(chord,f,v=.9,dur=.227,up=False):
    for j,m in enumerate(chord[::-1] if up else chord):
        tone(m,f+j*U(.097,.129),.046*U(.88,1)*v,'u',.268-.075*j,dur+.009*j)
def shaker(f,v=.5):
    t=np.arange(6700)/rate
    env=(1-np.exp(-t/.009))*np.exp(-t/.032)
    a=unit(bp(rng.normal(size=len(t)),4100,12600)*env)
    put(drums,f-.095,taper(a),v*.041,.32)
def sweep(f,v=.6):
    t=np.arange(11000)/rate
    env=np.maximum(0,np.sin(pi*rate*t/11000))**1.3
    a=unit(bp(rng.normal(size=len(t)),990,8300)*env)
    put(drums,f-1.44,taper(a),v*.019,-.36)
def woodtap(f,hz,amp,p=0):
    t=np.arange(5100)/rate
    a=.41*np.sin(2*pi*hz*t)*np.exp(-t/.024)+.49*np.sin(2*pi*2.47*hz*t)*np.exp(-t/.012)+.27*np.sin(2*pi*4.14*hz*t)*np.exp(-t/.007)
    a+=bp(rng.normal(size=len(t)),505,6900)*np.exp(-t/.004)*.7
    put(props,f,unit(taper(a,.0006)),amp,p)
def plop(f,hz,v,p=0):
    t=np.arange(11900)/rate
    phase=2*pi*hz*(t-.026*(1-np.exp(-t/.029))*.83)
    a=(np.sin(phase)+.23*np.sin(2.04*phase))*np.exp(-t/.042)
    put(props,f,unit(taper(a,.0017,.06)),v,p)
# Melody.  Six exposures to the quarter. Off-beats lean slightly late.
melody=[
# the three little coffee beans
(0.14,72,1.02),(3.12,76,.84),(6,79,1.07),(9.2,81,.85),(12,79,.92),(15.34,76,.71),(18,74,.97),(22.0,67,.61),
# jump, jump, jump
(24,72,1.14),(27.64,76,.82),(30,79,.93),(34.17,81,.86),(39.19,85,.88),(43.11,83,.79),(46.14,81,.63),
# step down with the three landings
(50,81,.96),(55,77,.84),(60,74,1.12),(63.61,71,.71),(66,67,.81),(70.04,71,.57),
# cup glides on
(72,76,1.06),(75.4,79,.85),(78,83,.93),(82.01,79,.77),(86.1,76,.48),(88.21,79,.8),(90,81,.95),(93.93,76,.71),
# pilot light
(96,77,1.07),(99.59,74,.73),(102,69,.89),(109.1,71,.87),(114,74,.96),(118.12,77,.64),
# needle advances, leave air for the drop
(120.21,79,.88),(123.79,81,.61),(126.1,83,.81),(130.19,86,.64),
# espresso
(144.11,84,.84),(150.09,79,.57),(153.49,76,.65),(156,74,.69),(159.67,71,.57),(162,68,.71),(165.33,71,.56),
(168.07,72,.89),(171.65,76,.68),(174.14,79,.68),(178.09,76,.64),(182.87,70,.58),(186.03,67,.95),(189.9,70,.64),
# cup tips, rosetta
(192,69,1.1),(195.62,72,.82),(199.92,77,.73),(204.08,80,.91),(208,77,.78),(211.13,72,.65),(214.79,67,.6),
(216.09,72,1.01),(219.57,76,.82),(222.17,79,1.01),(225.31,81,.87),(228.05,78,.96),(231.81,76,.71),(234,74,1.02),(237.79,69,.66),
# swing sign and cadence
(240,72,.92),(243.58,74,.79),(246,77,1.05),(250.06,81,1.09),(253.31,79,.62),(258.04,71,.87),(261.5,74,.72),
(264,76,1.04),(267.77,72,.79),(270,67,.89),(273.64,69,.71),(276,72,1.06),(278.93,79,.83),(281.31,84,.79)]
for f,m,v in melody:wood(m,f,v)
# Short answers on the lower bars
for f,m in [(20.24,64),(24.13,60),(41.13,64),(56.7,62),(65.16,59),(80.26,64),(89.91,61),(96.11,57),(119.93,59),(138.04,62),(147.37,64),(154.8,60),(169.19,57),(182.07,60),(196.18,60),(206.41,60),(212.18,56),(217.1,60),(226.09,64),(235.1,62),(244.1,62),(249.99,65),(252.03,62),(261.69,59),(265.71,60),(276.09,60),(277.21,64),(278.42,69),(281.4,72)]:
    tone(m,f,.068,'m',-.218,1.17)
# pizzicato bass and brushed nylon offbeats
harm=[
(36,[55,60,64]),(43,[57,60,64]),(36,[55,59,64]),(33,[55,61,64]),
(38,[53,60,65]),(43,[53,59,64]),(40,[55,59,62]),(33,[55,61,64]),
(38,[57,60,65]),(43,[53,59,62]),(43,[57,59,65]),(31,[53,59,62]),
(36,[55,59,64]),(40,[56,62,64]),(33,[55,60,64]),(36,[55,58,64]),
(41,[57,60,64]),(41,[56,60,62]),(40,[55,60,64]),(38,[54,60,64]),
(38,[53,57,60]),(43,[53,59,62]),(36,[55,60,64]),(36,[52,55,57,62,64])]
for j,(m,ch) in enumerate(harm):
    f=j*12
    v=[.69,.9,1.05,.9,1,.93,1,.88,1.02,.77,.84,.48,.83,.77,.87,.91,1,.91,1.07,.93,1,.92,1,.95][j]
    if j!=11:bass(m,f+.08,v,1.34 if j==23 else .86)
    if j not in [0,8,11,23]:guitar(ch,f+6+U(-.144,.146),v,.271)
    if j in [2,4,7,13,15,17,19,21]:guitar(ch[:2],f+9.66,.375,.124,True)
    if j in [3,5,13,15,20]:bass(m+7,f+7.6,.394,.267)
    if j==23:guitar(ch,f+.29,.94,.894)
    if j not in [0,10,11,23]:
        shaker(f+.108,.34*v);shaker(f+3.55,.28*v);shaker(f+6,.68*v);shaker(f+9.65,.3*v)
        if j%2==1:sweep(f+5.6,.62)
    if j in [1,2,3,4,5,6,7,9,12,13,14,15,16,18,19,20,21,22]:
        t=np.arange(8800)/rate
        a=np.sin(2*pi*(71*t+.843*(1-np.exp(-122*t))))*np.exp(-t/.051)
        put(drums,f,taper(a),.03*v)
# Live recordings
def spot(bus,n,lo,hi,f,v,pan=0,spd=1,hp=100,lp=15300,up=.004,dn=.082,mid=1):
    a=change(trim(n,lo,hi),spd)
    a=bp(a,hp,lp)
    a=taper(a,up,dn)
    if mid!=1:a=a.mean(axis=1)[:,None]*(1-mid)+a*mid
    put(bus,f,unit(a),v,pan)
def clink(frame,vol,spd=1,pan=0):
    spot(props,460242,2.972,3.594,frame-.636/spd,vol,pan,spd,210,10900)
def whoosh(fr,dur,v,pan=0):
    t=np.linspace(0,1,int(rate*dur/12))
    a=bp(rng.normal(size=len(t)),309,2350)*(np.sin(t*pi)**1.5)
    put(props,fr,unit(a),v*.669,pan)
def slide(fr,dur,v,p):
    t=np.linspace(0,1,int(rate*dur/12))
    a=bp(rng.normal(size=len(t)),630,2800)*(np.sin(t*pi)**1.7)*(.67+np.sin(t*43)**2)
    put(props,fr,unit(a),v,p)
    whoosh(fr+.35,dur-.7,v*.726,p)
for i in range(3):
    pan=.17-i*.26
    for j,t in enumerate([.1,9,18]):
        woodtap(t+i*3,568+61*i+81*j,.085-.016*j,pan)
    plop(28.95+i*5,637+118*i,.07,-.1-i*.112)
    whoosh(29+i*5,7,.032,-.15)
    spot(props,539319,[.559,1.289,1.698][i],[.854,1.623,2.087][i],49.81+i*5,[.078,.094,.074][i],-.179+.13*i,[.91,1.19,.845][i],410,11300,.009,.09)
    woodtap(50+5*i,445+i*44,.1,-.26+.14*i)
whoosh(61.63,3.41,.036)
woodtap(65,298,.17);woodtap(68.91,382,.068);woodtap(70.93,432,.029)
spot(props,460242,2.98,3.201,64.35,.087,0,.772,250,5200)
slide(73,7.59,.062,-.31)
clink(80.17,.122,.912,-.23)
plop(84.13,439,.048,-.21)
whoosh(85.22,6,.046,-.18)
clink(94,.155,1.183)
clink(97.72,.042,1.089)
spot(props,697806,0,.421,106.69,.218,-.12,.911,83,15700,.0007)
for i,f in enumerate([113.8,115.98,119.48,120.69,121.71,123.12]):
    spot(props,697806,.004,.113,f,.045+.003*i,.14,1.42+.12*(i%3),300,6800,.0005,.04)
# Motor starts, the pressure rises and the first drop falls.
spot(machine,824112,.798,2.89,117.0,.098,.054,1.235,84,5400,.015,.178)
spot(machine,832445,.033,2.761,123.26,.077,.05,1.08,82,6100,.152,.655)
spot(machine,832445,14.873,19.343,143.45,.119,.03,1.108,91,9400,.344,.198)
spot(machine,832445,19.84,20.388,142.62,.134,-.016,1.02,380,12000,.005,.089)
plop(144.26,956,.103,-.04)
spot(machine,859767,1.209,4.311,146.97,.164,.018,1.114,129,13400,.089,.26)
spot(machine,859767,7.989,9.316,172.91,.123,.03,1.415,151,11700,.216,.128)
spot(machine,832445,23.92,24.412,177.31,.075,.076,1.,240,13000)
woodtap(177.91,286,.055)
plop(179.9,1153,.04,.02)
slide(185.26,7,.043,0)
whoosh(192,7.36,.044,-.16)
clink(200.115,.172,.948,-.107)
woodtap(200.07,377,.059,-.098)
plop(211.01,646,.064,-.075)
plop(216.17,819,.033,-.072)
plop(222.22,1051,.038,-.097)
whoosh(216.01,7.738,.024)
whoosh(243.0,7,.059,-.25)
woodtap(250.11,335,.117,-.246)
woodtap(257.67,456,.031,-.23)
spot(props,460242,.992,1.62,248.96,.076,-.137,.805,530,9100)
# A faint pocket of genuine room tone underneath the score
for j in range(5):
    spot(machine,832445,24.85,30.04,j*56.4,.005,0,1,103,7100,.184,.23)
# Very small wooden room, stereo early reflections and decorrelated late tail
def room(bus,time=.77,strength=.14):
    out=bus.copy()
    for k in range(2):
        n=round(rate*time)
        t=np.arange(n)/rate
        ir=bp(rng.normal(size=n),185,7750)*np.exp(-6.3*t/time)
        ir[:int(rate*(.023+k*.005))]=0
        for ts,amp in [(.031,15),(.048,7),(.067,6),(.086,4)]:ir[round((ts+U(-.004,.006))*rate)]+=amp
        ir/=np.linalg.norm(ir)
        out[:,k]+=strength*sf.fftconvolve(.68*bus[:,k]+.32*bus[:,1-k],ir)[:len(bus)]
    return out
def stats(name,a):
    print(name,'peak %5.2f rms %5.2f dB'%(db(np.max(abs(a))),db(lvl(a))))
def write(s,a):wavfile.write(out/(s+'.wav'),rate,np.round(np.clip(a,-1,1)*32767).astype('int16'))
def auto(track,marks):
    return track*np.interp(np.arange(len(track))/F,*zip(*marks))[:,None]
music=room(xylo,1.07,.19)+room(strings,.94,.129)+room(drums,.58,.085)
music=auto(music,[(0,1),(98,1),(106,.78),(116,.89),(126,.82),(136,.51),(146,.78),(174,.76),(185,.98),(201,.98),(220,1.),(283,.98),(287.99,.09)])
props=room(props,.56,.132)
machine=room(machine,.41,.069)
for s in ['xylo','strings','drums','music','props','machine']:stats(s,globals()[s])
full=music+props+machine
gain=.818/np.max(np.abs(full))
for title,bus in [('01_Xylophone',music),('02_Props',props),('03_Espresso',machine),('MOKA-MINI',full)]:
    a=taper(bus*gain,.005,.221);stats(title,a);write(title,a)
print('RMS dBFS in 1 s blocks')
for a in (music,props,machine,full):
    print(np.round(db(np.sqrt(np.mean((gain*a.reshape(length,-1))**2,axis=1)))).astype(int))

