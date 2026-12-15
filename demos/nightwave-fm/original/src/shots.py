from common import *
from city import city,rain
from balcony import ledge, canopy
from radio import radio,matrix
from horizon import paints,seashot,meteor
from flight import flight,whale
def establishment(t):
    dx=round(74*(1-out(t,-.38,4.94)))
    im=city(t,dx)
    ledge(im,t,dx,look=-.87*ease(t,2.77,3.56))
    if t>3.54:
        d=ImageDraw.Draw(im)
        p=ease(t,3.54,4.2)
        pts=bez([(138+dx,192),(151+dx,208),(160+dx+34*p,210-p*56)])
        path(d,pts,'101227',13);path(d,[(x,y-2) for x,y in pts],'1c1a35',7)
        x,y=pts[-1]
        dot(d,x,y,'101227',8);dot(d,x,y-2,'24203d',6)
        path(d,[(x-4,y-7),(x+4,y-7),(x+7,y-3)],'76cdef',1)
    canopy(im,t,dx)
    return im
def bokeh(t):
    bg=city(t,0,train=False)
    u=round(177+9*(t-4))
    bg=bg.crop((u,73,u+195,169)).resize((W,H))
    bg=bg.filter(ImageFilter.GaussianBlur(2.55)).resize((160,90)).resize((W,H),Image.Resampling.NEAREST)
    r=random.Random(32);d=ImageDraw.Draw(bg)
    for i in range(44):
        x=round(r.randrange(520)-22*(t-4));y=r.randint(1,234)
        c=r.choice(['7af3fe','ff8589','ffa565','ff45ad','809cff'])
        radius=r.randint(2,9)
        if not 0<=x<W:continue
        dot(d,x,y,mix(bg.getpixel((x,y)),c,.39),radius)
        light(bg,x,y,3*radius,3*radius,c,.5)
    return bg
def paw(im,t,px,py):
    # Through the wrist to three bent toes
    p=out(t,4.01,4.68)
    q=ease(t,5.12,5.78)
    y=round(py+2-85*(1-p)-12*(1-ease(t,4.60,4.94))-118*q+2*sin(t*7))
    x=round(px-133+132*p-125*q)
    if x<-35:return
    d=ImageDraw.Draw(im)
    neck=bez([(-50,y-53),(x*.3,y-21),(x-28,y-61),(x,y-26)])
    low=bez([(x-12,y-14),(x-43,y-2),(x*.38,y+9),(-35,y+28)])
    poly(d,neck+low,'101328')
    path(d,neck,'35305a',7);path(d,neck,'ec728b',2)
    path(d,low,'4b354e',3)
    path(d,[(a,b+12) for a,b in neck],'211e40',19)
    for i in range(3):
        xx=x*.67-i*29
        poly(d,[(xx-3,y-34),(xx+11,y-34),(xx+23,y-13),(xx+10,y-22),(xx+9,y-15)],'101328')
    dot(d,x-7,y-17,'101328',27,18)
    for i in [2,1,0]:
        a=x-23+i*17;b=y-11-abs(i-1)*2
        dot(d,a,b,'0c1022',12,13);dot(d,a,b-3,'1a1836',11,12)
        path(d,[(a-8,b+7),(a-3,b+11),(a+3,b+12),(a+10,b+8)],'b66263',1)
        path(d,[(a+9,b+6),(a+10,b),(a+8,b-4)],'46345c',2)
    path(d,[(x-16,y-34),(x-1,y-32),(x+15,y-25),(x+20,y-18)],'fb9b8d',2)
def closeup(t):
    im=bokeh(t);d=ImageDraw.Draw(im)
    p=ramp(t,4,6)
    scale=1.23+.26*p
    yaw=26-p*12;pitch=12-5*p
    sy=round(228+10*p)
    box(d,0,sy-16,W,H-sy+16,'513459')
    box(d,0,sy-15,W,1,'c96a80')
    r=random.Random(24)
    for j in range(130):box(d,r.randrange(W)-round(7*p),sy+r.randint(-12,43),r.randint(1,36),1,r.choice(['393058','6c4166','8a4963','b0576a']))
    dot(d,259,sy+5,'261931',160,14)
    light(im,257,sy+18,220,24,'de4c20',.72)
    down=ease(t,4.8,4.97)-ease(t,5.09,5.29)
    on=ease(t,4.978,5.1)
    pos=radio(im,t,256+7*p,sy-62*scale+2*down,scale,yaw,pitch,0,down,on,76,turn=-1.75,beat=bell(t,5.36,.18),eve=.69)
    if on:
        light(im,*pos([49,-24,32]),86,48,'24f6d2',(.18+.26*bell(t,5.21,.12))*on)
        light(im,*pos([-8,46,30]),13,11,'4dfce3',on)
    px,py=pos([-61,-71+6*down,16])
    paw(im,t,px,py)
    if 4.94<t<5.36:
        a=out(t,4.94,5.36)
        for v in [-1.08,-.62,-.2]:
            k=44*a
            path(d,[(px+(24+k)*cos(v),py+(24+k)*sin(v)),(px+(26+k+18*(1-a))*cos(v),py+(26+k+18*(1-a))*sin(v))],'ffe283',max(1,round(4*(1-a))))
    rain(im,t,.4,True)
    return im
def macro(t):
    im=Image.new('RGB',(W,H),'#301735')
    p=ramp(t,6,8)
    yaw=-19+p*29;pitch=5+4*p;roll=-10+p*14
    scale=2.8+.93*p+2.35*ease(t,7.74,8)
    xy=(matrix(yaw,pitch,roll)@[49,-24,33])[:2]*scale
    hz=76+12.8*ease(t,6.04,7.49)
    hz=round(hz,1)
    pos=radio(im,t,258-20*p-xy[0],99+32*p-xy[1],scale,yaw,pitch,roll,0,1,hz,-1.8+2.8*ease(t,6.04,7.48),beat=.5+.5*cos(t*tau*4),eve=.58)
    w,z=pos([48,-24,32]);light(im,w,z,222,105,'1ecee2',.14+.28*bell(t,7.51,.10))
    if t>7.35:
        g=ramp(t,7.35,7.74)
        starx,stary=pos([75,-36,33])
        star(ImageDraw.Draw(im),starx,stary,10*sin(pi*g),'fffac2')
        light(im,starx,stary,45,53,'efffa7',sin(pi*g))
    return im
if __name__=='__main__':
    for t in [3.98,4,4.55,5,5.65,6,7.5,7.97]:
        save_test(finish(establishment(t) if t<4 else closeup(t) if t<6 else macro(t)),f'c{t}',1)


def rays(im,t,x,y):
    d=ImageDraw.Draw(im);r=random.Random(81)
    for i in range(156):
        theta=r.uniform(0,tau);z=(t-8.03-r.random()*.76)/1.32
        radius=18+z*r.uniform(62,372)
        size=r.uniform(.4,3.75)
        c=r.choice(['fff69c','feffe2','85fff6','ffd965'])
        if z<=0 or z>1.02:continue
        px=x+cos(theta)*radius;py=y+sin(theta)*radius-41*z*z
        if not (0<=px<W and 0<=py<H):continue
        star(d,px,py,round(size*sin(pi*z)),c)
def passage(t):
    q=ease(t,8.26,10.05)
    move=ease(t,9.99,11.52)
    dx=-26*move
    dy=147*move
    hx=round(152-16*ease(t,9.78,11.7)+26*ease(t,11.68,13.35)-66*ease(t,13.34,14.))
    scroll=-12+22*ease(t,8.25,10.98)+37*ease(t,10.96,14.1)
    x,y=182,139
    if q<1:im=city(t,0,train=False)
    if q>0:
        sea=seashot(t,hx,scroll)
        if q==1:im=sea
        else:
            theta=np.arctan2(Y-y,X-x)
            dist=np.sqrt((X-x)**2+(Y-y)**2)
            phase=dist-(q*364)+q*(4*np.sin(9*theta+3*t)+3*np.cos(17*theta+6*t))
            data=np.where((phase<0)[...,None],np.asarray(sea),np.asarray(im))
            lum=np.clip(1-abs(phase)/4,0,1)
            glow=np.exp(-abs(phase)/11)
            extra=(np.abs(phase-9)<1.0)*.69+(np.abs(phase+12)<.78)*.5
            im=arrim(data+(lum+glow*.59+extra)[...,None]*np.array([232,254,158]))
    if move<1:
        ledge(im,t,dx,dy,ease(t,8.45,9.41),1-ease(t,8.18,8.89),1,.92*ease(t,8,9.07)-.45*ease(t,9.15,10.05))
        canopy(im,t,dx,round(-102*move))
    if t<10.4:
        d=ImageDraw.Draw(im)
        for i in range(3):
            u=ramp(t,8+i*.115,8.86+i*.115)
            rad=round(92*u)
            if 0<u<1:
                for a,b in [(197,256),(293,328),(8,58),(122,164)]:
                    c=mix('6affff','fffbab',u)
                    d.arc((x-rad,y-rad,x+rad,y+rad),a+round(u*9),b+round(u*9),fill=col(c),width=1+int(u<.4))
        rays(im,t,x,y)
        flash=bell(t,8.29,.21)
        star(d,x,y,round(flash*18),'fffead','ffffdc')
        light(im,x,y,115,112,'71f7f2',flash*1.11)
    return im
def home(t):
    dx=round(17*(1-ease(t,21.3,26.45)))
    sky,cx=paints(t,472+round(11*ease(t,21.95,25.78)),dx*.18)
    meteor(sky,193,-4,110,t,22.48,1.27)
    meteor(sky,305,-21,120,t,23.3,1.04,.41)
    light(sky,246,130,268,76,'f94e6d',.30)
    wx=367-(t-22)*76
    wy=55+16*cos((t-22)*1.32)
    whale(sky,t+.3,wx,wy,.45-.056*(t-22),-11+16*sin((t-22)*1.04),1,False)
    im=city(t,dx,True,sky,False)
    ledge(im,t,dx,0,.06,0,1,1.26)
    canopy(im,t,dx)
    r=random.Random(475);d=ImageDraw.Draw(im)
    for i in range(92):
        a=r.random();x=(r.randrange(W)-t*(2+6*a))%W
        y=(r.randrange(249)+6*sin(t+i)+t*(6+14*a))%245
        if a>.37:dot(d,x,y,r.choice(['fffca2','ffaf69','ffd96e']),0)
        else:star(d,x,y,round(2*max(0,sin(t*5+i))),'ffc589')
    x,y=182+dx,139
    if t>24.98:
        p=ramp(t,24.98,25.85)
        u=x+204*(1-p);v=y-158*(1-p)
        for i in range(88):
            f=p-(87-i)*.004
            if f<0:continue
            xx=x+204*(1-f);yy=y-158*(1-f)
            path(d,[(xx,yy),(xx+1,yy-1)],mix('6783d9','ffeda5',i/87),1+int(i>72))
        n=1+3*sin(pi*p)+17*ease(t,25.73,26.04)
        star(d,u,v,n,'fff6a0','fffde7')
        light(im,u,v,55,55,'ffdd71',.65+1.3*ease(t,25.74,26))
    return im

