"""Wind through the window. Original score and procedural stereo field for SHANLAN."""
import numpy as np
from scipy import signal
from scipy.io import wavfile
from pathlib import Path
from scene import ROOT,DURATION
FS=48000
N=FS*DURATION
tau=2*np.pi
rng=np.random.default_rng(12072)
def envelope(t,a,b):
    x=np.clip((t-a)/(b-a),0,1)
    return x*x*(3.-2*x)
def rnd(n):return rng.standard_normal(n)
def band(x,lo,hi):
    sos=signal.butter(3,[lo,hi],btype='bandpass',fs=FS,output='sos')
    return signal.sosfilt(sos,x,axis=0)
def rms(x):return np.sqrt(np.mean(x*x))
def norm(x):return x/(rms(x)+1e-11)
def noise(n,lo,hi):return norm(band(rnd(n),lo,hi))
def at(buff,t,source,vol,pan=0.):
    i=int(t*FS)
    n=min(len(source),len(buff)-i)
    if n<=0:return
    buff[i:i+n]+=source[:n,None]*vol*np.sqrt([1.-pan,1.+pan])
def voice(t,f,amp,decay,sweep=0.,phase=0.):
    return amp*np.sin(tau*f*(t+sweep*(1.-np.exp(-t*19.)))+phase)*np.exp(-t/decay)
# Time, string number, sounding harmonic, energy, lateral position, optional pressed slide (semitones).
phrases=[
    (.46,4,3,.82,-.21,0),(2.14,6,3,.55,.17,0),(3.12,7,3,.46,.13,0),
    (4.78,7,1,.71,-.13,0),(5.06,7,4,.51,.20,0),(7.44,6,4,.50,.13,0),(8.30,4,4,.39,-.11,0),
    (9.69,3,3,.54,-.18,0),(11.07,5,4,.56,.17,0),(12.39,7,4,.32,.23,0),
    (13.94,7,2,.74,-.02,0),(15.86,3,2,.38,-.21,2),(16.80,4,4,.36,.14,0),
    (18.82,2,1,.62,-.18,0),(19.16,2,3,.52,.07,0),(20.82,6,2,.44,.11,0),(21.67,4,3,.55,-.09,0),
    (23.83,7,4,.47,.22,0),(24.73,5,4,.42,.13,0),(26.22,3,4,.39,-.05,0),
    (26.89,7,2,.72,-.13,0)]
strings=[0.,65.4064,73.4162,87.3071,97.9989,110.,130.8128,146.8324]
def qin(string,mode,slide):
    """Damped partials of a plucked silk string. The touched node suppresses
    non-matching partials after the very short initial bridge transient."""
    t=np.arange(int(FS*5.35))/FS
    f0=strings[string]*2**(rng.uniform(-2,2)/1200)
    low=mode==1
    pressing=slide!=0
    if pressing:
        curve=envelope(t,.172,.665)
        wiggle=7*np.sin(tau*4.1*t)*envelope(t,.58,.93)
        bend=np.cumsum(2**((slide*curve+wiggle/100.)/12))/FS
    else:
        bend=t+(1-np.exp(-t*17))*(.000325 if low else .000089)+.000009*np.sin(7*t)
    sound=np.zeros(len(t))
    excite=rng.uniform(.086,.132)
    tension=rng.uniform(.0000031,.000012)
    for j in range(1,46):
        f=f0*j*(1+tension*j*j)**.5
        if f>9800:break
        if j%mode and j>13:continue
        nn=max(j/mode,1.)
        pitch=np.sin(np.pi*j*excite)
        timbre=(.45+.55*abs(pitch))*rng.uniform(.91,1.12)
        timbre*=np.sign(pitch)*np.exp(-f/4950)
        bridge=.70+.43*np.exp(-((f-275)/116)**2)+.18*np.exp(-((f-522)/80)**2)
        amp=timbre*bridge/nn**(1.03 if low else 1.42)
        if j%mode:
            duration=.023+.002*j
            amp*=.099
        else:
            duration=(1.03 if low else .99)/(1+.45*(nn-1)**.88)
            duration*=rng.uniform(.89,1.12)
        ph=rng.uniform(-.48,.48)
        phase=tau*f*bend+ph
        vibration=np.sin(phase)+.21*np.sin(phase+tau*(f*.00058+.145)*t+.38)
        rate=duration*(.8+.25*np.exp(-f/2000))
        decay=(.63*np.exp(-t/rate)+.37*np.exp(-t/(rate*.28)))
        sound+=amp*decay*vibration
    sound*=1.-np.exp(-t/.0021)
    sound=sound/np.percentile(abs(sound[:12000]),99.84)
    # A quiet fingernail release, the wooden cavity and sympathetic open strings.
    fret=noise(len(t),810,5350)
    touch=(.155*noise(len(t),150,1680)+.078*fret)*np.exp(-t/.014)
    wood=np.zeros_like(sound)
    for freq,a,d in [(107,.105,.124),(158,.086,.085),(232,.095,.056),(327,.113,.061),(483,.071,.046),(690,.048,.032),(1220,.045,.019)]:
        wood+=voice(t,freq,a*rng.uniform(.51,1.14),d,.00062,rng.uniform(0,6.28))
    for neighbour in strings[1:]:
        p=round(f0*mode/neighbour)
        if abs(neighbour*p-f0*mode)<2.0 or abs(neighbour*2-f0)<2.:
            wood+=.023*np.sin(tau*neighbour*t*2+.5)*np.exp(-t/.84)*envelope(t,0,.072)
    sound+=(wood+touch)*(1 if low else .69)*(1-np.exp(-t/.00048))
    if pressing:
        sound+=.027*fret*np.exp(-((t-.385)/.18)**2)
    sound*=1.-envelope(t,4.41,5.33)
    return sound
def room(src):
    y=src.copy()
    t=np.arange(int(3.32*FS))/FS
    mid=(src[:,0]+src[:,1])*.5
    for ch in range(2):
        early=np.zeros(len(t))
        for delay,gain in [(21.8,.108),(33.1,-.073),(62.5,.079),(77.1,.066),(99.,-.048),(157,.047)]:
            early[int((delay+rng.uniform(-4,4))*FS*.001)]=gain
        tail=noise(len(t),90,5100)*np.exp(-t*3.43)+1.22*noise(len(t),90,1590)*np.exp(-t*2.5)
        tail*=envelope(t,.024,.088)*(1.-envelope(t,2.8,3.29))
        ir=early+.39*tail/np.sqrt(np.sum(tail*tail))
        y[:,ch]+=signal.fftconvolve(mid,ir,mode='full')[:len(src)]
    return y
def score():
    instrument=np.zeros((N,2))
    for t,string,mode,a,pos,slide in phrases:
        at(instrument,t,qin(string,mode,slide),a,pos)
        r=np.arange(3600)/FS
        brush=noise(len(r),1250,4800)*np.sin(np.pi*r/.075)**3
        at(instrument,t-.052,brush,.0085*a,pos)
    instrument=band(instrument,44,11900)
    return room(instrument)
def natural():
    water=np.zeros((N,2))
    breath=np.zeros_like(water)
    t=np.arange(N)/FS
    wind=(.68+.13*np.sin(t*.82)+.15*np.sin(t*1.546-.32)+.29*np.exp(-((t-16.3)/2.1)**2))
    # Decaying, upward chirping bubbles in a distant narrow stream.
    for i in range(6500):
        start=rng.uniform(.0,DURATION)
        f=np.exp(rng.uniform(np.log(330),np.log(3050)))
        length=rng.uniform(.004,.024)*np.sqrt(720/f)
        k=np.arange(int(length*FS*6.3))/FS
        phi=tau*f*(k+.5*rng.uniform(.006,.076)*k*k/length)+rng.uniform(0,tau)
        x=np.sin(phi)*np.exp(-k/length)*envelope(k,0,.00165)
        at(water,start,x,rng.uniform(.04,.9)**2,rng.uniform(-.93,.93))
    water=norm(water)
    for c in range(2):
        current=.57*noise(N,320,1640)+.40*noise(N,860,5810)+.21*noise(N,6120,10600)
        water[:,c]=(.29*water[:,c]+current)*(.93+.13*np.sin(.743*t+c*1.6))
        rustle=noise(N,1300,6170)*(.17+.075*np.sin(2.1*t+c))
        breath[:,c]=(.76*noise(N,97,464)+.37*noise(N,420,1040)+rustle)*wind
        # The moment at which the cool mist starts.
        breath[:,c]+=.61*noise(N,1230,6500)*envelope(t,13.87,14.38)*(1.-envelope(t,15.,18.7))
    water*= (.57+.27*envelope(t,13,18)+.39*np.exp(-((t-21.17)/2.28)**2))[:,None]
    return water,breath
def main():
    out=ROOT/'audio';out.mkdir(exist_ok=True)
    t=np.arange(N)/FS
    music=score()
    water,air=natural()
    track=norm(music);water=norm(water)*.087;air=norm(air)*.078
    fade=(envelope(t,0,.71)*(1-envelope(t,27.37,29.97)))[:,None]
    mix=(track+water+air)*fade
    gain=.828/np.max(abs(mix))
    for name,x in [('Qin',track*fade),('Stream',water*fade),('Wind',air*fade),('SHANLAN',mix)]:
        vals=x*gain
        print(name,'RMS / peak (dBFS)',20*np.log10(rms(vals)),20*np.log10(abs(vals).max()),flush=True)
        wavfile.write(out/(name+'.wav'),FS,vals.astype('f4'))
if __name__=='__main__':main()
