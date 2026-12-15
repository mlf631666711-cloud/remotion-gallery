"""TIKO / Pocket beat. All times in seconds, all voices synthesized at render time."""
import math
import numpy as np
from scipy import signal
from scipy.io import wavfile
from functools import lru_cache
RATE=48000
def grid(bar,step):
    return 2.*bar+.125*step+.013*(step%2)
def drumchart():
    notes=[]
    def put(t,i,g=1.): notes.append((t,i,g))
    for t,i,g in [(0,0,1),(.25,5,.77),(.5,1,1.),(.75,2,.83),(.875,2,.42),(1,0,1.),(1.125,4,.9),(1.25,5,1.),(1.5,0,.87),(1.75,3,.72),(2,0,1.),(2.25,2,.62),(2.75,5,.64),(3,0,1.),(3.25,2,.7),(3.50,1,.92),(3.775,5,.86)]:
        put(t,i,g)
    for b in range(2,14):
        if b==3:
            pairs={0:[0,3,8],1:[4,12],2:[6,9,10,14],3:[7,15],4:[2,11],5:[5,13],6:[1],7:[]}
        elif b==4:
            pairs={0:[0,6,10],1:[4,12,14,15],2:[2,5,7,9,11],3:[8],4:[3],5:[1,13],6:[6],7:[11]}
        elif b==7:
            pairs={0:[0,6,11],1:[4,12],2:[2,10,15],4:[3,9],5:[7],6:[0],7:[14]}
        elif b==8:
            pairs={0:[0,3,8,10,12],1:[4,12,14,15],2:[2,6,9,11,13,14,15],3:[6],4:[1,7],5:[5,10],7:[0]}
        elif b==10:
            pairs={0:[0,6,10],1:[4,11,12,13,14,15],2:[2,3,6,7,10,13],3:[5],4:[3,8],5:[9],7:[12]}
        elif b==13:
            pairs={0:[0,6,8],1:[4,12],2:[2,6,10],4:[3,7],5:[11,14],7:[8]}
        else:
            pairs={0:[0,3,6,8,11] if b%2 else [0,6,8,10,15],1:[4,12],2:[2,5,6,10,13,14],3:[14] if b%2 else [6],4:[3,9] if b%2 else [2,11],5:[1,7,13] if b%2 else [3,9,14],6:[0] if b in (5,9,11) else [],7:[0] if b in (2,6,12) else []}
        for i,steps in pairs.items():
            for k in steps:
                gain=1.
                if i==0 and k%4:gain=.81
                if i==1 and k%4:gain=.52
                if i==2:gain=.8 if k%2==0 else .43
                if i>=3:gain=.74 if k%2==0 else .6
                put(grid(b,k),i,gain)
    put(28,0,.98);put(28,7,.65);put(28.25,5,.73);put(28.5,4,.9);put(29,0,.59)
    return sorted(notes)
notes=drumchart()
def activity(t):
    down=[0.]*8;flash=[0.]*8;pulse=0
    for when,i,amp in notes:
        d=t-when
        if not -.055<d<.65:continue
        k=math.exp(-max(d,0.)*10.)*amp*max(0.,min(1.,d*80+1))
        if i==0:pulse=max(pulse,k)
        flash[i]=max(flash[i],k)
        down[i]=max(down[i],amp**.4*math.exp(-((d-.02)/(.048 if d<.02 else .073))**2))
    return down,flash,pulse
def make():
    rng=np.random.default_rng(2026)
    Fs=RATE
    length=Fs*30
    DR=np.zeros((length,2)); SYN=DR.copy();FX=DR.copy();DEL=DR.copy();VERB=DR.copy()
    def bus(track,t,wave,level,pan=0,r=0,d=0):
        j=int(round(Fs*t));a=max(0,j);b=min(length,j+len(wave))
        if b<=a:return
        y=wave[a-j:b-j,None]*level*np.sqrt(np.array([1-pan,1+pan]))
        track[a:b]+=y
        if d:DEL[a:b]+=d*y
        if r:VERB[a:b]+=r*y
    def T(d):return np.arange(round(Fs*d))/Fs
    def Hz(m):return 440*2**((m-69)/12.)
    def filt(x,f,typ='lowpass',n=2):return signal.sosfilt(signal.butter(n,f,btype=typ,fs=Fs,output="sos"),x,axis=0)
    def noise(t):return rng.standard_normal(len(t))
    pi=np.pi
    def sin(x):return np.sin(x*2*pi)
    def env(t,a,d,tail=.02):
        return (1-np.exp(-t/a))*np.exp(-t/d)*np.minimum(1.,(t[-1]-t)/tail)
    def drum(i,gain):
        if i==0:
            t=T(.54)
            body=sin(47*t+1.83*(1-np.exp(-t*32))+1.13*(1-np.exp(-t*225)))
            body=np.tanh(1.53*body+.23*body**2)
            kick=body*env(t,.00065,.141)+.235*filt(noise(t),8500)*env(t,.0001,.004)
            return kick*.786
        if i==1:
            t=T(.34)
            snap=filt(noise(t),[960,12400],'bandpass')
            snap2=filt(noise(t),[1150,2700],'bandpass')
            body=sin(t*177+.7*(1-np.exp(-t*127)))+.33*sin(t*321)
            return .345*body*env(t,.0003,.051)+(.176*snap+.27*snap2)*sum(env(np.maximum(0,t-d0),.00025,D) for d0,D in [(0,.007),(.009,.005),(.017,.008),(.026,.057)])
        if i==2 or i==3:
            t=T(.41)
            k=sum(np.sign(sin(t*f)) for f in [423,732,1131,1487,1876,3085])
            w=filt(noise(t)+k*.177,[6830,15500],'bandpass')
            return w*env(t,.00012,.025 if i==2 else .116)*(.188 if i==2 else .122)
        if i==4:
            t=T(.48)
            return .327*(sin(293.664*t+.56*(1-np.exp(-t*41)))+.28*sin(588*t)*np.exp(-t*19))*env(t,.00068,.083)
        if i==5:
            t=T(.18)
            return .192*(sin(t*887)+.58*sin(t*1357)+.4*noise(t))*env(t,.00019,.016)
        if i==6:
            t=T(.32)
            return .146*(sin(t*430+42*t**.57)+.4*sin(t*1181))*env(t,.001,.048)
        else:
            t=T(.48)
            return .172*(sin(t*587.3+.34*sin(t*1174.6))+sin(t*880)*.45)*env(t,.002,.088)
    kickduck=np.ones(length)
    for j,(t,i,g) in enumerate(notes):
        wave=drum(i,g)
        pan=(0,.02,-.36,.39,-.37,.47,.24,0)[i]
        bus(DR,t,wave,g,pan,[.025,.152,.084,.1,.23,.2,.21,.16][i],.10 if i==5 else 0)
        if i==0:
            a=round(t*Fs);n=T(.33)
            kickduck[a:a+len(n)]=np.minimum(kickduck[a:a+len(n)],1-.69*np.exp(-13*n))
        if t>=5.96 and t<10.01:
            n=T(.13)
            click=filt(noise(n),[600,3700],'bandpass')*env(n,.0003,.009)+sin(517*n)*env(n,.0006,.012)
            bus(FX,t-.012,click,.125,(i%4-1.5)*.38,.114)
    # Glassy FM plucks over wide electric piano voicings
    def pluck(t,note,vel,p=0,mode=0):
        x=T(1.27); f=Hz(note);fund=x*f
        phase=2*pi*fund+(1.64 if mode==0 else .99)*sin(fund*(2.002 if mode==0 else 1.001))*np.exp(-x*17.)
        y=(np.sin(phase)+.23*sin(fund*2.004)+.16*sin(fund*.501))*env(x,.003,.168 if mode==0 else .325)
        bus(SYN,t,y,vel,p,.28,.175)
    # compact sampler signature
    for t,n in [(.25,74),(.76,81),(1.0,77),(2.,74),(2.24,77),(2.75,81),(3.,86),(3.75,84)]:
        pluck(t,n,.12 if t<2 else .16,.21*math.sin(t*8.))
    for b in range(1,15):
        k=(b-2)%4 if b<14 else 0
        root,voicing=[(26,[53,57,60,64]),(29,[57,60,64,67]),(31,[59,62,65,69]),(34,[57,60,62,65])][k]
        if b==1:root,voicing=26,[53,57,60,64]
        for pos,dur,vel in ([(0,1.65,.94)] if b in (1,7,8) else [(0,.3,1.),(5,.18,.64),(10,.46,.79)] if b<14 else [(0,.79,.87)]):
            for j,m in enumerate(voicing):
                f=Hz(m)
                x=T(dur+.49)
                for sign in [-1,1]:
                    ph=x*f*(1+sign*.0033)
                    y=np.tanh(sin(ph+.13*sin(ph*2.003)*np.exp(-x*6.2))+.35*sin(ph*2.002)+.19*sin(ph*3.002)+.12*sin(ph*4.002))
                    y*=env(x,.008,.86)*np.exp(-np.maximum(0.,x-dur)*10.)
                    bus(SYN,grid(b,pos)+j*.006,y,.048*vel,sign*.87,.323)
        if b==14:pattern=[(0,0,.77)]
        elif b in (1,7):pattern=[(0,0,.75),(8,12,.35),(11,7,.32)]
        else:pattern=[(0,0,.305),(3,12,.156),(6,0,.222),(9,7,.15),(10,0,.24),(14,10,.151)] if b%2==0 else [(0,0,.37),(4,12,.195),(7,7,.135),(8,0,.251),(11,12,.147),(13,0,.25)]
        for pos,dx,dur in pattern:
            n=root+dx
            f=Hz(n)
            x=T(dur+.126);ph=x*f+.069*(1-np.exp(-x*70.))
            y=np.tanh(1.42*sin(ph)+.452*sin(2*ph)*np.exp(-x*3.)+.28*sin(3*ph)+.19*sin(4*ph)*np.exp(-x*9.)+.16*sin(5*ph))
            bus(SYN,grid(b,pos),y*env(x,.003,.66)*np.exp(-np.maximum(0.,x-dur)*42.),.298 if dx==0 else .227)
        hooks=[[(0,74),(3,77),(6,81),(7,77),(10,84),(14,81)],[(0,79),(4,77),(7,72),(11,76),(13,77)],[(2,79),(5,83),(8,86),(10,88),(14,86)],[(0,81),(3,77),(6,74),(9,72),(12,69)]]
        if b in (2,5,6,9,10,11,12,13):
            for j,(pos,m) in enumerate(hooks[k]):
                pluck(grid(b,pos),m,.163 if j%2==0 else .123,(-1)**j*.18)
                if b in (11,12,13):pluck(grid(b,pos)+.008,m-12,.094,(-1)**(j+1)*.32,1)
        if b in (7,8):
            for j,p in enumerate([0,3,6,8,11,14]):
                pluck(grid(b,p),voicing[j%4]+12,.126,.35*math.cos(j*pi/2),1)
        if b in (3,4):
            for j,p in enumerate([0,6,10]):pluck(grid(b,p),voicing[j%4]+12,.093,(-1)**j*.38)
    for t,m in [(28,74),(28.25,77),(28.5,81),(29,86)]:
        pluck(t,m,.211,0.,1)
        pluck(t,m-12,.102,-.12,1)
    # whooshes and detents are keyed to lens travel and knob turns
    for t,dur,a,pan in [(1.56,.65,.23,.52),(2.91,.63,.148,-.4),(5.98,.56,.255,.55),(9.96,.63,.222,-.4),(13.96,.85,.282,.41),(17.96,.84,.24,-.36),(19.52,.53,.136,.48),(21.97,.78,.27,-.41),(23.96,.51,.15,.4),(25.96,.71,.25,.56),(28.43,.34,.135,-.22)]:
        x=T(dur*1.7);q=x/dur
        wind=noise(x)
        f1=filt(wind,[240,1750],'bandpass')
        f2=filt(wind,[2300,9200],'bandpass')
        y=(f1*.92+f2*.34*np.exp(-17*(q-1)**2)+.25*sin(127*x+483*x**2))*np.exp(-((q-.91)*3.44)**2)
        bus(FX,t-dur,y,a,pan,.33)
        bus(FX,t-dur+.043,y*.69,a,-pan,.38)
    for t,n,span in [(1.69,9,.7),(2.53,6,.34),(18.92,7,.62),(19.7,11,.69),(20.55,9,.58),(21.34,6,.38)]:
        for j in range(n):
            x=T(.06)
            y=(filt(noise(x),[1350,4900],'bandpass')+.5*sin(x*1104)+.36*sin(x*2730))*env(x,.0001,.004)
            bus(FX,t+span*(.5+math.asin((j/n-.5)*1.74)/2.14),y,.126,.22,.108)
    out=DR+SYN*kickduck[:,None]+FX
    for j in range(1,5):
        h=int(Fs*.375*j)
        out[h:]+=DEL[:-h,::(-1 if j%2 else 1)]*.56**(j-1)
    for ch in range(2):
        t=T(1.31)
        ir=filt(noise(t),[252,8200],'bandpass')*env(t,.018,.229)
        ir/=np.linalg.norm(ir)
        out[:,ch]+=signal.fftconvolve(VERB[:,ch],ir)[:length]
    out=filt(out,32,'highpass')
    out+=.145*filt(out,1490,'highpass')
    out+=.095*filt(out,[410,1900],'bandpass')
    spread=out.mean(axis=1)[:,None]
    out=spread+(out-spread)*1.32
    out*=np.minimum(1,np.arange(length)[::-1]/(.43*Fs))[:,None]
    out=np.tanh(out*1.405)*.715
    print('peak/rms',np.max(abs(out)),np.mean(out**2)**.5)
    wavfile.write('TIKO - Pocket Beat.wav',Fs,np.int16(out*32767))
if __name__=='__main__':make()
