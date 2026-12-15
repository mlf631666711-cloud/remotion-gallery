from common import *
from scipy import signal, ndimage
from scipy.io import wavfile
from functools import lru_cache
SR=48000
N=DURATION*SR
tt=np.arange(N)/SR
rng=np.random.default_rng(3150)
rr=random.Random(41)
def hz(n):return 440*2**((n-69)/12)
def dur(s):return round(s*SR)
@lru_cache(100)
def span(s):return np.arange(dur(s))/SR
def step(t,a,b):
    v=np.clip((t-a)/(b-a),0.,1.)
    return v*v*(3-2*v)
def gate(t,length,atk=.004,rel=.065):
    return step(t,0,atk)*step(t,length,length-rel)
def filt(y,lo=0,hi=0,order=2):
    if lo and hi:sos=signal.butter(order,[lo,hi],'bandpass',fs=SR,output='sos')
    elif lo:sos=signal.butter(order,lo,'highpass',fs=SR,output='sos')
    elif hi:sos=signal.butter(order,hi,'lowpass',fs=SR,output='sos')
    else:return y
    return signal.sosfilt(sos,y,axis=0)
def rms(x):return np.sqrt(np.mean(x*x)+1e-10)
def noise(t,lo=0,hi=0):
    x=filt(rng.standard_normal(len(t)),lo,hi)
    return x/rms(x)
def ph(f):return np.cumsum(f)*tau/SR
def sn(p):return np.sin(p)
def sosc(t,n):return sn(t*tau*hz(n))
def bus():return np.zeros((N,2),'f')
PAD,KEY,DRM,BASS,TOP,FX,AIR,REVERB,ECHO=range(9)
parts=[bus() for i in range(9)]
def add(chan,start,z,v=1,pan=0,rev=0,echo=0):
    ix=dur(start);left=max(0,ix);right=min(N,ix+len(z))
    if right<=left:return
    y=z[left-ix:right-ix]
    if y.ndim==1:y=y[:,None]
    if isinstance(pan,np.ndarray):
        p=pan[left-ix:right-ix]
        lr=np.sqrt(np.stack((1-p,1+p),axis=1))
    else:lr=np.sqrt([1-pan,1+pan])
    q=(y*(v*lr)).astype('f')
    parts[chan][left:right]+=q
    if rev:parts[REVERB][left:right]+=q*rev
    if echo:parts[ECHO][left:right]+=q*echo
def tine(a,n,l,v,pan=0):
    t=span(l+.42);p=t*tau*hz(n)
    m=.62*sn(2.004*p)*np.exp(-t*5.7)+.13*sn(5*p)*np.exp(-t*31)
    y=(sn(p+m)+.16*sn(2*p+.22)+.095*sn(3*p+m)+.11*sn(7.011*p)*np.exp(-t*11))*np.exp(-t*1.98)
    y+=.27*sn(p*.997+.4)*np.exp(-2*t)
    add(KEY,a,y*gate(t,l+.42,.004,.42),v,pan,.42,.06)
def chime(a,n,v=.09,pan=0,l=.78,echo=.29,rev=.41,chan=TOP):
    t=span(l);p=t*tau*hz(n)
    y=(sn(p+.63*sn(p*3.008)*np.exp(-24*t))+.33*sn(p*2.003)*np.exp(-5*t)+.13*sn(p*4.021)*np.exp(-11*t)+.21*sn(p*.9991+.03))*np.exp(-3.6*t/l)
    add(chan,a,y*gate(t,l,.002,l*.17),v,pan,rev,echo)
def warm(a,n,l,v,pan):
    t=span(l+.48);k=rr.random()*tau
    f=hz(n)
    vib=.37*sn(t*3.18+k)
    p=t*tau*f+vib
    y=np.zeros_like(t)
    for m,s in [(1,.62),(2,.26),(3,.14),(4,.083),(5,.078),(6,.037),(7,.026),(8,.016)]:
        y+=s*(sn(m*p*1.0037)+sn(m*(p*.997+1.18-.18*vib))+.48*sn(m*(p*1.0005+2.25)))
    y+=.49*sn(p+.7)
    add(PAD,a,y*gate(t,l+.48,.22,.54),v,pan,.4)
def pluck(a,n,l,v,pan=0,dl=.23):
    t=span(l+.14);p=hz(n)*tau*t
    y=sn(p)+.45*sn(2*p)*np.exp(-8*t)+.29*sn(3*p)*np.exp(-14*t)+.17*sn(5*p)*np.exp(-20*t)
    y+=.21*sn(.996*p+.45)
    y=np.round(y*26)/26
    add(KEY,a,y*gate(t,l+.14,.003,.14)*np.exp(-6*t),v,pan,.21,dl)
def sing(a,n,l,v=.11,pan=0,old=None,layer=1):
    t=span(l+.093)
    f=hz(n)*(1+.0039*sn(31.8*t)*step(t,.1,.3))
    if old!=None:f+=(hz(old)-hz(n))*np.exp(-t*87)
    p=ph(f)
    y=sn(p)+.27*sn(p*2+.52)+.24*sn(3*p)+.11*sn(p*4+.77)+.085*sn(5*p)+.046*sn(p*7)
    y=.66*y+.21*sn(p*1.006)+.19*sn(p*.995+.29)
    y+=.16*sn(.5*p)*layer
    env=(.72+.28*np.exp(-t*8))*gate(t,l+.093,.009,.106)
    add(TOP,a,y*env,v,pan,.34,.33)
    if layer:chime(a,n+12,v*.132,-pan-.09,.35,.22)
def bass(a,n,l,v=.19,slide=0):
    t=span(l+.046)
    f=hz(n)*(1+.027*np.exp(-t*30)+slide*step(t,l-.11,l))
    p=ph(f)
    y=sn(p)+(.28+.146*np.exp(-t*9))*sn(p*2)+.176*sn(p*3)+.091*sn(p*4)*np.exp(-t*6)+.087*sn(p*5)*np.exp(-t*5)
    y=np.tanh(y*1.42)
    add(BASS,a,y*gate(t,l+.046,.005,.058)*(.77+.23*np.exp(-t*12)),v)
kicks=[]
def kick(a,v=.39,n=32):
    t=span(.48)
    p=ph(hz(n)+99*np.exp(-33*t)+145*np.exp(-102*t))
    y=np.tanh(1.53*sn(p))*np.exp(-7.9*t)
    y+=.21*noise(t,1520,8700)*np.exp(-254*t)
    add(DRM,a,y*gate(t,.48,.0009,.095),v)
    kicks.append((a,v))
def snare(a,v=.19):
    t=span(.34)
    p=ph(179+104*np.exp(-44*t))
    y=(sn(p)+.28*sn(p*1.79))*np.exp(-19*t)*.94
    y+=.72*noise(t,1300,10300)*np.exp(-15*t)+.38*noise(t,420,1980)*np.exp(-12.8*t)
    add(DRM,a,y*gate(t,.34,.001,.055),v,-.07,.19)
    for i in range(3):
        u=span(.129)
        add(DRM,a+.008*i,noise(u,760,6900)*np.exp(-(55 if i<2 else 25)*u)*gate(u,.129,.0007,.015),.31*v,(i-1)*.31,.12)
def hat(a,v=.032,long=False,p=.3):
    t=span(.29 if long else .097)
    h=noise(t,7300,16500)+.29*noise(t,3970,6000)
    h*=np.exp(-t*(18 if long else 64))*gate(t,t[-1],.0007,.02)
    add(DRM,a,h,v,p,.054)
def splash(a,v=.049):
    t=span(1.76)
    for i in [-1,1]:
        h=(noise(t,5800,18000)+.38*noise(t,2170,6700))*np.exp(-3.01*t)
        add(DRM,a,h*gate(t,1.76,.004,.25),v,.65*i,.087)
def rim(a,v=.074):
    t=span(.14)
    s=sn(t*tau*477)+.7*sn(t*tau*829)+.29*noise(t,720,6220)
    add(DRM,a,s*np.exp(-t*45)*gate(t,.14,.001,.023),v,-.3,.22,.19)


# D maj9 / E 6 / C# m7 / F# m9, resolving to A at the ident
voicings={
'D': (38,[50,57,61,66,69,76]),
'G': (32,[52,59,64,68,71,76]),
'E': (28,[52,59,64,68,73,78]),
'C': (37,[49,56,59,64,68,71]),
'F': (30,[54,57,61,64,68,73]),
'S': (28,[52,57,59,64,66,71]),
'B': (35,[47,54,57,61,66,69]),
'A': (33,[45,52,59,61,64,69,76])}
pattern='DGFSD ECFDECFBESA'.replace(' ','')
def score():
    # each measure has sixteen 16th-note positions
    for bar,ch in enumerate(pattern):
        start=bar*2
        root,nn=voicings[ch]
        heavy=bar in [4,5,6,8,9,10,13,14]
        weight=[.8,.72,.68,.22,.91,.96,.97,.74,1.1,1.1,1.09,.84,.75,1.,.99,1.2][bar]
        length=1.98 if bar not in [2,3,7,12,14,15] else {2:1.64,3:1.3,7:1.54,12:1.53,14:.98,15:1.69}[bar]
        for j,n in enumerate(nn):
            pan=[-.14,.56,-.58,.37,-.37,.65,-.62][j]
            warm(start,n,length,.032*weight,pan)
            if bar!=3:tine(start+.011*j,n,length,.039*weight,pan*.7)
        if bar<3:
            bass(start,root,1.15,.083)
            for j,n in enumerate(nn[2:5]):
                pluck(start+1.249+.013*j,n,.23,.037,-.2+j*.2)
        if heavy or bar==11:
            for k in (3,6,10,14):
                if bar==14 and k>=8:continue
                if k==6 and bar%2:continue
                for j,n in enumerate(nn[2:5]):
                    pluck(start+k*.125+j*.007,n,.126,.04,.54-j*.48,.11)
            orders=[2,4,3,5,4,2,3,4,2,4,3,5,2,3,4,5]
            for j,k in enumerate(orders):
                if bar==14 and j>=8:continue
                if bar not in [8,9,10,13,14] and j%2==1:continue
                pluck(start+j*.125+.007*(j%2),nn[k]+12,.081,.0195 if j%2 else .025,(-1)**(j//2)*.55,.17)
            rhythmic=[(0,0,2.6),(3,0,1),(5,12,.7),(6,7,1.73),(8,0,2.5),(11,12,1.26),(13,7,1),(15,0,.74)]
            if bar%2:rhythmic=[(0,0,3.5),(4,12,.79),(6,0,1.56),(9,0,1.72),(11,7,1.8),(14,12,.78)]
            if bar==14:rhythmic=[(0,0,3.77),(4,12,1.15),(6,7,1.27),(8,0,4.23),(13,12,1)]
            for j,i,beats in rhythmic:
                bass(start+j*.125,(28 if bar==14 and j>=8 else root)+i,beats*.125,.162 if i else .208)
        if bar in [4,5,6,8,9,10,11,13,14]:
            for j in ([0,3,6,8,11] if bar in [4,6,11,13] else [0,4,8,12]):
                if bar==14 and j>=12:continue
                kick(start+.125*j,.32 if j%4 else .389)
            for j in [4,12]:
                if bar==14 and j==12:continue
                snare(start+.125*j,.154 if bar==11 else .18)
            for j in range(16):
                if bar==14 and j>=12:continue
                if j%2 and bar not in [5,8,9,10,13]:continue
                strong=j%4==2
                hat(start+j*.125+.009*(j%2),.049 if strong else (.017 if j%2 else .025),strong and j%8==6,.25 if j%2 else -.28)
            if bar%2 and bar!=11:snare(start+1.86,.055)
        if bar==7:
            bass(14,30,1.21,.21,-.12);kick(14,.37)
            for j in range(6):hat(14+.125*j,.029-j*.002)
            rim(14.5,.079)
        if bar==12:
            kick(24,.28);bass(24,35,1.38,.141);rim(24.5);rim(25.25,.051)
        if bar==14:
            for j,n in enumerate(voicings['E'][1]):
                warm(29,n,.83,.031,(-1)**j*.49);tine(29+j*.013,n,.62,.047,(-1)**j*.42)
        if bar==15:
            bass(30,33,1.37,.17);kick(30,.35)
    for t in [8,16,22,26,30]:splash(t,.05 if t in [16,26] else .034)
    # Answering phrase on the electric piano
    for a,n,vel in [(.25,73,1),(.63,76,.78),(1.02,78,.97),(1.76,73,.67),(2.25,71,.75),(2.75,68,.62),(3.62,64,.74),(4.25,69,.62)]:
        tine(a,n,.6,.075*vel,-.06)
        chime(a,n+12,.027*vel,.29,.85,.42)
    # Radio call sign
    for t0 in [5.08,30.0]:
        for i,n in enumerate([81,85,88,90 if t0<10 else 93]):
            chime(t0+[0,.126,.25,.507][i],n,.058+(.019 if i==3 else 0),.12*(i-2),.89,.32,.48)
            pluck(t0+[0,.126,.25,.507][i],n-12,.17,.058,-.15)
    # Opening melody, then a higher variation over the breach
    lines={
     4:[(0,78,3),(3,76,1),(4,73,3),(8,69,2),(10,73,2),(12,76,2),(14,78,2)],
     5:[(0,80,5),(6,76,2),(8,71,3),(11,73,2),(14,71,2)],
     6:[(0,68,3),(3,71,1),(4,73,3),(7,76,1),(8,80,2),(10,78,2),(12,76,2),(14,73,1.5)],
     7:[(0,73,5),(6,69,2),(8,68,2)],
     8:[(0,81,6),(6,80,2),(8,78,3),(11,76,2),(14,73,2)],
     9:[(0,71,2),(2,76,2),(4,80,3),(8,83,3),(11,81,2),(13,80,2)],
     10:[(0,80,3),(3,76,1),(4,73,3),(8,76,2),(10,80,2),(12,85,3)],
     11:[(0,81,4),(6,80,2),(8,78,5),(14,76,1.8)],
     12:[(0,73,2.5),(4,71,3),(8,66,3),(12,69,2)],
     13:[(0,71,2.6),(3,73,1),(4,76,3),(7,78,1),(8,80,4),(12,76,2),(14,73,2)],
     14:[(0,78,3),(3,76,1),(4,73,3),(8,71,2),(10,73,2),(12,76,2),(14,80,2)],
     15:[(0,81,7)]}
    last=None
    for bar,line in lines.items():
        for i,(j,n,d) in enumerate(line):
            a=bar*2+j*.125
            vol=.099 if bar in [4,5,6,13,14] else .119
            if bar==7:vol=.073
            if bar in [11,12,15]:
                chime(a,n,.094,-.085,.93,.36)
                tine(a+.006,n-12,.4,.068,.14)
                if bar==11:sing(a,n,.125*d,.061,.03)
            else:
                sing(a,n,d*.119,vol,0,last if i!=0 and last!=None and abs(last-n)<=5 else None)
            if bar in [8,9,10] and d>=2:
                below={81:73,80:71,78:69,76:68,73:64,71:64,83:76,85:76}[n]
                sing(a+.012,below,d*.116,.041,-.28,None,0)
                chime(a,n,.025,.27,.59)
            last=n
    # suspended build, passing starlight and final drum fill
    for a,n in [(7.48,88),(7.62,93),(7.75,97),(7.875,100),(15.24,61),(15.375,64),(15.5,69),(15.625,73),(15.75,76),(15.875,80)]:
        pluck(a,n,.12,.05,.28,.38)
    for j in range(4):
        snare(15.48+.125*j,.037+.022*j)
        snare(29.5+.125*j,.053+.021*j)


def whoosh(center,width,v=.055,bright=True,swipe=1):
    t=span(width*2.44)
    z=t-width
    env=np.exp(-np.abs(z/np.where(z<0,width*.37,width*.6))**1.36)*gate(t,width*2.44,width*.3,width*.46)
    y=noise(t,79,492)+.32*noise(t,440,1504)+(.16 if bright else .025)*noise(t,1673,6711)
    y+=.62*sn(ph(63+159*step(t,width*1.43,width*.35)))
    add(FX,center-width,y*env,v,.57*swipe*np.tanh(z/width*4),.2)
def impact(a,v=.183):
    t=span(1.11)
    y=sn(ph(42+77*np.exp(-t*17)))+noise(t,57,170)*np.exp(-t*7)*.39
    add(FX,a,y*np.exp(-t*4.8)*gate(t,1.11,.006,.21),v,0,.13)
def citysound():
    # rain on sheet metal, drips from the eave
    t=span(9.9)
    for p in [-1,1]:
        y=noise(t,124,623)*.87+noise(t,641,4200)*.57+noise(t,4021,11912)*.42
        vol=(1-.37*step(t,3.8,4.62))*(1-.67*step(t,5.67,6.42))
        add(AIR,0,y*gate(t,9.9,.13,1.88)*vol,.018,p)
    for i in range(243):
        a=rr.uniform(.01,8.94);t=span(.071)
        q=rr.uniform(706,3290)
        y=(sn(ph(q*(1-.34*np.exp(-t*143))))+.55*noise(t,1591,8000))*np.exp(-t*97)
        add(AIR,a,y*gate(t,.071,.0008,.015),rr.uniform(.013,.055)*(1-.6*ease(a,3.85,6)),rr.uniform(-.95,.95),.23)
    # Approaching electric train, rail joints and Doppler shift
    t=span(4.71)
    pan=.76*np.tanh(1.1*(1.82-t))
    env=gate(t,4.71,.86,1.5)
    p=ph(96-8*np.tanh((t-1.09)*1.77)+.38*sn(t*17))
    y=.49*sn(p)+.19*sn(2.01*p)+.095*sn(p*6.18)+.052*sn(p*12.07)+.035*sn(p*17.398)
    y+=noise(t,52,205)*.74+noise(t,240,600)*.21+noise(t,1200,3183)*.11
    add(AIR,0,y*env,.051,pan,.12)
    for j in range(10):
        for i in [0,.068]:
            a=.36+j*.317+i;t=span(.16)
            z=noise(t,125,1020)+sn(ph(101+83*np.exp(-t*60)))+.46*noise(t,1130,3102)
            add(AIR,a,z*np.exp(-t*25)*gate(t,.16,.001,.023),(.047 if not i else .036)*ease(a,0,.87)*(1-.6*ease(a,2.8,3.4)),.41*(-1)**j,.24)
    whoosh(.57,.51,.052,False,-1)
    # two collar bells and soft movement of fur
    for a,n in [(3.36,98),(3.466,101),(3.86,93)]:
        chime(a,n,.024,-.36,.42,.11,.31,FX)
    whoosh(4.08,.35,.042,True,1)
    # moulded switch
    for a,m,v in [(4.898,1,.088),(4.985,.69,.144),(5.13,1.32,.108),(5.168,.78,.046)]:
        t=span(.109)
        y=(sn(t*tau*369*m)+.71*sn(t*tau*1104*m)+.43*sn(t*tau*1556*m))*np.exp(-t*75)
        y+=noise(t,300,8100)*np.exp(-t*168)+.69*noise(t,160,640)*np.exp(-t*59)
        add(FX,a,y*gate(t,.109,.00032,.026),v,-.17,.098)
def tuner():
    # VFO hiss and detents
    t=span(1.51)
    scan=step(t,.012,1.497)
    m=.52+.42*sn(scan*tau*5.8)+.084*sn(scan*tau*31)
    phase=ph(268+983*scan**1.17+226*sn(scan*11))
    sig=sn(phase+1.2*sn(phase*2))
    z=noise(t,310,5821)+.34*noise(t,2926,10940)
    y=.030*z*(1.26-m)+.032*sig*m
    add(FX,5.993,y*gate(t,1.51,.052,.067),1,.27*sn(8*t),.088)
    for i in range(22):
        a=6+1.485*np.arccos(1-2*(i+.25)/22.)/pi
        t=span(.048)
        y=(noise(t,930,6033)+.59*sn(t*tau*(1530+i*14)))*np.exp(-t*178)
        add(FX,a,y*gate(t,.048,.0004,.012),.066,.27)
    for i,n in enumerate((73,76,81,85,88)):
        a=6.26+[0,.104,.531,.607,.73][i]
        t=span(.108)
        y=np.tanh(4*sosc(t,n)+1.7*sosc(t,n-12))*gate(t,.108,.004,.03)
        add(FX,a,y,.034,.17)
    for a,n in [(7.455,88),(7.535,93)]:
        t=span(.145)
        add(FX,a,np.tanh(1.7*sosc(t,n))*gate(t,.145,.003,.057),.067,0,.39,.14)
    whoosh(7.975,.46,.071)
    impact(8,.19)
    for i,n in enumerate([62,69,74,78,81,85,88,90,93,97]):
        a=8.032+i*.066+.003*i*i
        chime(a,n,.046+rr.random()*.013,.76*sin(i*1.1),.72,.36,.51,FX)
    t=span(1.86)
    p=ph(78+912*t*t)
    add(FX,8,sn(p+.74*sn(2*p))*gate(t,1.86,.22,.85),.019,.52*sn(t*6),.44)
    whoosh(9.36,1.03,.043,True,-1)


def seasound():
    for pan in (-1,1):
        t=span(10)
        wash=.38+.34*sn(t*2.03+.6*pan)+.23*sn(t*2.64+.86)
        y=noise(t,57,562)*.78+noise(t,483,2188)*wash+.44*noise(t,1350,7990)*wash**2
        add(AIR,8.45,y*gate(t,10,1.89,1.03),.027,pan)
    for j in range(3):
        # gulls passing across the sun
        t=span(.49);f=854+317*np.sin(pi*step(t,.01,.46))-259*step(t,.21,.49)
        p=ph(f*(1-.054*j)+21*sn(t*57))
        y=sn(p+.24*sn(p*2.03))+.22*sn(2*p)
        add(AIR,11.25+j*.443,y*gate(t,.49,.154,.253),.016-j*.002,.28-j*.33,.76)
        whoosh(12.57+j*.34,.289,.027,True,-1)
    whoosh(13.94,.47,.042,False,-1)
    # submerged pressure wave, bubbles, and rising spray
    t=span(2.9)
    y=(sn(ph(48+57*step(t,.61,2.1)))+noise(t,30,128))*gate(t,2.9,1.61,1.02)
    add(FX,13.76,y,.076,.25-.35*step(t,.46,1.72))
    for j in range(120):
        a=rr.uniform(14.43,17.37);t=span(.16)
        f=rr.uniform(417,2877)
        z=sn(ph(f*(1-.56*np.exp(-t*29))))*np.exp(-t*rr.uniform(27,83))
        add(FX,a,z*gate(t,.16,.0015,.057),rr.uniform(.009,.045),rr.uniform(-.82,.82),.23)
    for i in [-1,1]:
        t=span(3.16)
        bursts=1+.28*sn(36*t+i)+.18*sn(61*t)
        y=noise(t,83,370)*gate(t,3.16,.38,2.42)*.98
        y+=noise(t,428,3095)*gate(t,3.16,.315,2.1)*.64*bursts
        y+=noise(t,2158,11200)*gate(t,3.16,.74,1.73)*.36
        add(FX,15.39,y,.050,i,.14)
    whoosh(15.76,.61,.055,True,-1)
    impact(15.54,.19)
    # Low, bending, harmonically related whale call
    for k,(a,base,l) in enumerate([(16.36,136.,2.62),(19.21,173.,1.81)]):
        t=span(l);z=t/l
        f=base*(.69+.61*step(z,0,.39)-.47*step(z,.42,.94))
        f*=1+.009*sn(t*22)+.004*sn(t*33)
        p=ph(f);amp=gate(t,l,.32*l,.54*l)
        y=(sn(p)+.67*sn(2*p+.36*sn(t*9))+.29*sn(3*p+.9)+.09*sn(5*p))
        y+=noise(t,290,609)*.12
        add(FX,a,y*amp,.070-k*.013,.4-.86*step(t,0,l),.84,.21)
    for j,n in enumerate([90,93,97,100,95,92,88,85,83,80,76]):
        chime(17.08+j*.198,n,.023,.73*sin(2*j),.84,.51,.58,FX)
    whoosh(20.86,1.36,.075,False,-1)
    whoosh(21.74,.48,.051,True,-1)
    # distant city, shooting star, product turn and wordmark
    for p in [-1,1]:
        t=span(5.1)
        add(AIR,21.37,noise(t,117,852)*gate(t,5.1,1,1.1),.009,p)
    for a,l in [(22.51,.42),(23.29,.56),(24.98,.89),(29.06,.73)]:
        t=span(l);z=t/l
        p=ph(1283-689*z+16*sn(17*t))
        add(FX,a,(sn(p)+.34*sn(2*p))*gate(t,l,l*.14,l*.63),.034 if a>24.9 else .018,.58-.93*z,.68)
    whoosh(25.9,.62,.053,True,-1)
    chime(25.85,93,.09,-.1,.91,.21,.37,FX)
    impact(26,.189)
    whoosh(26.42,.56,.047,True,-1)
    for i,n in enumerate([76,80,83,88]):
        a=27.12+i*.092
        t=span(.089)
        add(FX,a,np.tanh(2*sosc(t,n))*gate(t,.089,.002,.072),.050,.16+.12*i,.32,.17)
    for a,n in [(28,81),(28.23,85),(28.47,90),(29.51,88),(30.69,93)]:
        chime(a,n,.033,.24,.48,.26,.41,FX)


def room(x):
    y=bus()
    for i in range(2):
        t=span(2.32)
        ir=(noise(t,219,5453)*np.exp(-t*3.16)+noise(t,6612,12003)*.24*np.exp(-t*9))*gate(t,2.32,.064,.33)
        ir*=.62/np.linalg.norm(ir)
        for a in [.019,.028,.033,.047,.071,.11]:
            ir[dur(a+rr.random()*.004)]+=.113*(-1 if i else 1)
        y[:,i]=signal.oaconvolve(.69*x[:,i]+.31*x[:,1-i],ir)[:N]
    return y
def mixdown():
    duck=np.ones(N)
    for a,v in kicks:
        n=dur(a)-60;t=span(.31)
        duck[n:n+len(t)]=np.minimum(duck[n:n+len(t)],1-.49*(v/.39)*gate(t,.31,.003,.277))
    delay=bus()
    for j in range(1,5):
        i=dur(.375*j)
        delay[i:]+=parts[ECHO][:-i,::(-1)**j]*.57**(j-1)
    delay=filt(delay,335,7180)
    space=room(parts[REVERB]+delay*.42)
    parts[PAD][:]=filt(parts[PAD],129,5900)
    parts[KEY][:]=filt(parts[KEY],110,9300)
    parts[TOP][:]=filt(parts[TOP],168,10400)
    music=(parts[PAD]*1.05+parts[KEY]*1.05)*duck[:,None]+parts[DRM]*.88+parts[BASS]*(.29+.71*duck[:,None])+parts[TOP]*1.18
    env=parts[FX]+parts[AIR]*1.06
    # keep the four early seconds intimate and leave space for the switch
    master=music+space*1.11+.85*delay+env
    master=filt(master,27,19100)
    master*=1.0+.24*step(tt,7.77,6.73)[:,None]
    master*=gate(tt,32,.042,.83)[:,None]
    def db(x):return f'{20*np.log10(x+1e-8):5.1f}'
    for i in range(0,32,2):
        w=slice(dur(i),dur(i+2))
        print(i,*(db(rms(b[w])) for b in [parts[PAD],parts[KEY],parts[DRM],parts[BASS],parts[TOP],space,env,master]),db(np.max(np.abs(master[w]))))
    # slow bus compression then a linked look-ahead peak limiter
    meanpower=ndimage.uniform_filter1d(np.mean(master*master,axis=1),dur(.132))
    track=ndimage.uniform_filter1d(np.sqrt(np.maximum(meanpower,0)),dur(.095))
    g=(.16/np.maximum(track,.16))**.37
    z=master*g[:,None]*1.33
    z=np.tanh(z*.88)/.88
    peak=np.max(abs(z),axis=1)
    win=ndimage.maximum_filter1d(peak,dur(.048),origin=-dur(.02))
    gain=np.minimum(1,.848/np.maximum(win,1e-6))
    gain=ndimage.uniform_filter1d(gain,dur(.007))
    z*=gain[:,None]*.88
    print('mean',db(rms(z)),'pk',db(abs(z).max()),'stereo',np.corrcoef(z.T)[0,1])
    wavfile.write(ROOT/'test'/'mix.wav',SR,z.astype('f'))
if __name__=='__main__':
    print('score',flush=True)
    score()
    print('foley',flush=True)
    citysound();tuner();seasound()
    print('mix',flush=True)
    mixdown()

