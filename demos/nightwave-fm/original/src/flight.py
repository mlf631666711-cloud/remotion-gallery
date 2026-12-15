from whale import *
from scipy.interpolate import PchipInterpolator
flightpath=np.array([
[14.,96,372,318,1.26,41,47],
[15.0,105,321,249,1.27,45,23],
[15.42,116,274,199,1.25,47,13],
[16.,147,184,109,1.19,46,-1],
[16.68,193,116,62,1.07,37,-19],
[17.18,248,93,56,1.012,27,-29],
[17.82,356,77,66,1.02,18,-36],
[18.65,486,58,93,1.11,6,-49],
[19.48,535,28,128,1.21,-5,-70],
[20.,549,-15,132,1.35,-7,-93],
[20.75,563,-199,117,1.84,-2,-122],
[21.55,574,-512,71,2.04,8,-139],
[22.,582,-843,15,2.19,12,-155]])
flightvals=PchipInterpolator(flightpath[:,0],flightpath[:,1:])
def spray(im,t,x,surf,fore=False):
    d=ImageDraw.Draw(im)
    r=random.Random(341 if fore else 5671)
    q=t-15.27
    if q<0 or q>2.6:return
    # Laminar sheets and broken spindrift
    colors=['ffc990','ffefb8','ffbc86','d67b97','966da2'] if not fore else ['b4fcf7','97e8ed','77cced','427ac4','4950a1']
    water=['fff391','fffada','ffcf90'] if not fore else ['fffddb','a6fbfb','6bdbef']
    for j in range(2):
        side=(-1+2*j)
        h=sin(min(1,q/1.88)*pi)**1.3
        w=int((96+50*q)*h)
        if w<1:continue
        for n in range(3):
            r.seed((653 if fore else 947)+j*3+n)
            shift=side*(n*8+8)
            top=[];height=h*(50-12*n)*(1 if not fore else .76)
            for i in range(w+1):
                u=i/w
                xx=x+shift+i*side
                throat=height*(sin(pi*u)**.45)*(1.6-u)*(.36+.16*cos(24*u+t*9)+.14*sin(15*u-t*14)+.3*sin(6*u+1))
                yy=surf-throat+6*n+2*sin(34*u+t*4)
                top.append((xx,yy))
            poly(d,top+[(top[-1][0],surf+n*7),(x+shift,surf+n*7)],colors[2+n])
            path(d,top,water[n%3],2)
            for xx,yy in top[::2]:dot(d,xx,yy-2*r.random(),water[n%3],r.randrange(1,4))
        r.seed((771 if fore else 832)+j)
        for n in range(28):
            cx=x+side*r.uniform(9,97)*q**.4
            v=(q*.8+r.random())%1
            ht=r.uniform(5,80)*h
            if fore:ht*=.68
            pts=bez([(cx-side*30,surf+1),(cx-side*6,surf-ht*.24),(cx-side*9,surf-ht),(cx+side*(14+v*5),surf-ht*.86)],17)
            for i,(xx,yy) in enumerate(pts):
                dot(d,xx,yy,r.choice(water),max(0,h*(1-i/17)*r.uniform(3,9)))
        for n in range(178):
            a=q-r.uniform(0,.9)
            vx=r.uniform(-28,194);vy=r.uniform(32,233)
            px=x+(a*vx+r.randrange(24))*side
            py=surf-vy*a+148*a*a
            size=r.uniform(.2,2.3)
            c=r.choice(water)
            if a<0 or py>surf+5:continue
            s=max(1,size*(1-a*.6))
            dot(d,px,py,c,s,s*1.5)
            if n%16==1:star(d,px,py,s*2,'fffed4')
    if fore:
        for i in range(96):
            dist=r.uniform(-163,163)
            sx=x+dist*h*(1+.24*q);sy=surf+r.random()**2*30*h
            box(d,sx,sy,r.randint(3,15),1,r.choice(water))
def drops(im,t,x0,y0,scale,ang):
    d=ImageDraw.Draw(im)
    r=random.Random(33)
    # water separates from the skin and falls back below the camera
    for j in range(220):
        onset=r.uniform(15.64,17.86)
        u=t-onset
        p=r.uniform(4,300);c=r.choice(['ffeca2','acfffd','72e8ff','ffe3a0'])
        if u<=0 or u>1.2:continue
        px=x0+p*scale*cos(radians(ang))+u*(75+j%55)
        py=y0+p*scale*sin(radians(ang))+16*scale+u*(j%52)+156*u*u
        if py>H:continue
        if j%16==0:star(d,px,py,3*sin(pi*u),c)
        else:path(d,[(px,py),(px+1,py+3*u)],c)
def wakes(im,t,hz,shadow):
    d=ImageDraw.Draw(im);r=random.Random(111)
    u=shadow
    x=W+89-375*u
    y=hz+133-93*u
    for i in range(170):
        n=r.uniform(-83,102)
        w=((t*1.97+r.random())%1)
        px=x+n+w*84;py=y+n*.3+r.gauss(0,11)-w*8
        c=r.choice(['ffecae','d2fce9','5cf7f6','42cdd7'])
        if r.random()<u*.83:
            path(d,[(px,py),(px+w*11,py+2*w)],c)
    light(im,x,y,79,34,'22c1ff',u*.34)
def flight(t):
    hz,x,y,sz,a,dx=flightvals(t)
    hz=round(hz)
    im,cx=paints(t,hz,dx)
    shadow=ramp(t,13.96,15.63)*.82
    ocean(im,t,hz,cx,dx,blue=.22,shadow=shadow)
    surf=hz+73
    fx=286+30*ease(t,15.44,16.87)
    if t<15.8:wakes(im,t,hz,shadow)
    if t>15.26:
        spray(im,t,fx,surf)
        back=im.copy()
        if t>15.33:
            whale(im,t,x,y,sz,a,ease(t,16,18.42),trail=t>16.72)
            drops(im,t,x,y,sz,a)
        if surf<H+7:
            line=surf+np.sin(X*0.19+t*16)*2+np.sin(X*.28+t*21)*2
            npim=np.where((Y>line)[...,None],np.asarray(back),np.asarray(im))
            im=Image.fromarray(npim)
        spray(im,t,fx,surf,True)
        light(im,fx,surf,117,74,'ffcb76',bell(t,16,.46)*.64)
    if t>17.3:
        meteor(im,317,-45,266,t,17.64,1.12,.48)
        meteor(im,481,30,153,t,18.47,.9,.46)
        meteor(im,274,131,190,t,19.09,.72,.47)
        r=random.Random(47);d=ImageDraw.Draw(im)
        for i in range(128):
            f=(r.random()+t*r.uniform(.06,.19))%1
            px=520*f-12;py=r.randrange(-70,270)+sin(t+i)*5+(t-17)*20
            sz1=3*max(0,sin(t*5+i)-.43)*ease(t,17.75,18.54)
            star(d,px,py,sz1,r.choice(['ffe891','acfaf6','fc9c96']))
    return im
if __name__=='__main__':
    for t in [14.9,15.66,16,16.6,17.33,18.85,19.85,20.81,21.59]:
        save_test(finish(flight(t)),f'f{t}',1)

