from shots import establishment,closeup,macro,passage,flight,home
from common import *
from brand import endcard
import time
def frame(n):
    t=n/FPS
    if t<4:im=establishment(t)
    elif t<6:im=closeup(t)
    elif t<8:im=macro(t)
    elif t<14:im=passage(t)
    elif t<22:im=flight(t)
    elif t<26:im=home(t)
    else:im=endcard(t)
    flash=.42*bell(t,8,.075)+.46*bell(t,26,.084)+.055*bell(t,15.91,.21)
    a=finish(im,.92,flash)
    return a
def render(first=0,last=DURATION*FPS):
    start=time.perf_counter()
    for n in range(first,last):
        a=frame(n)
        a.save(ROOT/'frames'/f'{n:04d}.png',compress_level=1)
        if (n+1)%60==0:print(f'{n+1}/{last}',round(time.perf_counter()-start,2),flush=True)
def select(indices,name='review',cols=4,w=W):
    h=round(w*H/W);rows=(len(indices)+cols-1)//cols
    im=Image.new('RGB',(cols*w,(h+15)*rows),'#120f21');d=ImageDraw.Draw(im)
    for i,n in enumerate(indices):
        x=i%cols*w;y=i//cols*(h+15)
        a=Image.open(ROOT/'frames'/f'{n:04d}.png')
        im.paste(a.resize((w,h)),(x,y))
        label(d,x+4,y+h+3,f'{n:04d}   {n/FPS:.2f}','d7b181')
    im.save(ROOT/'test'/f'{name}.png')
if __name__=='__main__':render(*(int(v) for v in sys.argv[1:]))

