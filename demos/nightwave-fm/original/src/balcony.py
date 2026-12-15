from common import *
from radio import radio
from city import city,rain,cable

def drawcat(im,t,x0,y0,warm=0,look=0):
    imc=canvas(228,161);d=ImageDraw.Draw(imc)
    x,y=139,114
    c='0e1023';s='191934';p='292544';b=mix('52416b','bd5168',warm)
    rim=mix('4ec1eb','ffbe65',warm)
    pink=mix('ed5082','ff774f',warm)
    def shape(pts,k):poly(d,[(x+u,y+v) for u,v in pts],k)
    # The tail swings over the edge
    tail=bez([(x-8,y-9),(x-55,y-9),(x-39+7*sin(t*1.91),y+36),(x-68+7*cos(t*2),y+20+9*sin(t*2.2))])
    for wid,dy,cc in ((13,0,c),(11,-1,s),(2,-5,p)):
        path(d,[(a,v+dy) for a,v in tail],cc,wid)
        dot(d,*tail[-1],c,6)
    dot(d,tail[-1][0]+1,tail[-1][1]-2,s,4)
    # silhouette and rim of the body
    shape([(-24,-6),(-24,-22),(-18,-38),(-13,-50),(17,-52),(23,-34),(20,-34),(23,-25),(20,-26),(20,-7),(25,-5),(25,0),(-18,0)],c)
    dot(d,x-6,y-16,c,20,16)
    shape([(-25,-16),(-21,-30),(-17,-38),(-19,-39),(-12,-50),(14,-50),(15,-32),(11,-19),(6,-12),(5,-3),(-21,-3)],s)
    shape([(-24,-20),(-16,-39),(-16,-36),(-9,-41),(-7,-32),(-13,-34),(-12,-31),(-18,-30)],p)
    dot(d,x-9,y-13,p,14,12);dot(d,x-7,y-10,s,15,10)
    box(d,x-18,y-3,31,3,c)
    path(d,[(x+18,y-43),(x+22,y-34),(x+19,y-35),(x+22,y-26),(x+20,y-27),(x+20,y-8),(x+24,y-6)],rim)
    for xx in [5,16]:
        dot(d,x+xx,y-3,c,8,3);box(d,x+xx,y-6,6,1,b)
    # head in local coordinates with moving ears
    head=canvas(94,79);hd=ImageDraw.Draw(head)
    def hs(pts,k):poly(hd,[(42+u,46+v) for u,v in pts],k)
    e=round(4*bell((t+.4)%3.5,.42,.13))
    hs([(3,-12),(20,-29-e),(24,-8)],c)
    hs([(8,-12),(20,-27-e),(23,-7)],p)
    path(hd,[(62,17-e),(65,32)],rim,1)
    dot(hd,43,46,c,26,21);dot(hd,43,45,s,25,20)
    hs([(-25,-4),(-24,-33+e),(-6,-17),(10,-18),(22,-10),(25,1),(30,6),(27,8),(28,11),(17,16),(4,20),(-14,17),(-28,10),(-24,9),(-29,4),(-25,3)],c)
    hs([(-24,-3),(-23,-31+e),(-7,-15),(7,-16),(16,-9),(13,-1),(7,2),(12,4),(2,8),(10,11),(-4,15),(-20,11),(-24,5)],s)
    hs([(-21,-25+e),(-11,-15),(-20,-12)],b)
    hs([(-20,-23+e),(-14,-16),(-20,-16)],'b34f70')
    hs([(-12,-17),(-4,-21),(8,-20),(14,-18),(0,-17),(-6,-12)],p)
    path(hd,[(17,40),(18,14+e),(25,19+e),(33,28)],pink,1)
    path(hd,[(38,25),(52,26),(61,30),(66,36),(67,44),(72,51)],rim)
    path(hd,[(68,57),(52,65)],rim)
    box(hd,70,50,3,2,'fb8992')
    closed=any(abs(t-v)<.095 for v in [1.5,3.5,8.5,23.1,25.25])
    if not closed:
        dot(hd,61,45,'ffc056',4,6)
        dot(hd,62,44,'ffed86',3,5)
        dot(hd,63,44,'301836',1,4)
        box(hd,60,41,2,2,'fffce2');dot(hd,65,45,'ffffd9')
    else:path(hd,[(57,45),(61,47),(65,45)],'ffbb78')
    for n in range(3):box(hd,55+n*3,52-n,2,1,'ac6273')
    for n in range(2):path(hd,[(64,54+n*2),(79-n*2,52+n*7)],'f3baa0')
    head=head.rotate(look*16,center=(43,51),resample=Image.Resampling.NEAREST)
    blit(imc,head,x-42,y-110+round(sin(3.4*t)))
    # Wind takes two ends of a silk scarf
    for j in (1,0):
        n=50-j*12;pts=[]
        for k in range(n):
            f=k/(n-1)
            v=y-44+j*5+f*(3+j*11)+f*5*sin(t*6-6*f+j)+2*sin(3*f-t*3)
            pts.append((x-13-k,v))
        path(d,pts,'631e42',10-j*3)
        path(d,[(a,b-1) for a,b in pts],'fb493e' if not j else 'bd2941',8-j*3)
        path(d,[(a,b-4+j) for a,b in pts],'ff934a' if not j else 'e65037',2)
        path(d,[(a,b-1) for a,b in pts[-8:-5]],'ffcb64' if not j else 'f08542',8-j*3)
    shape([(-19,-51),(6,-45),(20,-48),(20,-39),(13,-36),(-15,-39),(-20,-42)],'8d1f40')
    shape([(-19,-51),(5,-46),(20,-48),(18,-42),(5,-39),(-18,-44)],'ff5136')
    path(d,[(x-18,y-51),(x+4,y-46),(x+20,y-48)],'ff9542',2)
    dot(d,x-15,y-46,'f43b39',6)
    dot(d,x+13,y-37,'7a2c3b',5);dot(d,x+13,y-38,'ffad40',4)
    box(d,x+12,y-41,3,2,'fff6ab');box(d,x+10,y-38,7,1,'c05932')
    blit(im,imc,x0-x,y0-y)
@lru_cache(2)
def sill(warm):
    r=random.Random(44);im=canvas(700,90);d=ImageDraw.Draw(im)
    pal=['753b51','e5785b','fcac66','844056','371d39','492246','b35550'] if warm else ['47345c','5f4f7d','9c6892','35315b','12142c','1a1b33','34325c']
    for sy,h,k in [(0,2,2),(2,20,0),(22,3,3),(25,40,5),(27,2,4),(32,2,6),(34,35,4)]:
        box(d,0,sy,700,h,pal[k])
    for i in range(340):
        y=r.randrange(25)
        box(d,r.randrange(700),y,r.randint(2,24),1,r.choice(pal[:4]))
    for x in range(11,720,78):
        box(d,x,25,3,49,pal[5]);box(d,x,26,1,48,pal[3])
        path(d,[(x+12,0),(x,23)],pal[4],2)
        path(d,[(x+14,0),(x+2,23)],pal[2],1)
        dot(d,x+8,30,pal[4],3);dot(d,x+8,28,pal[6])
    for i in range(40):box(d,r.randrange(700),23,r.randint(4,23),1,pal[2])
    return im
def plants(d,x,y,t,warm=0):
    r=random.Random(121)
    cols=['11162d','172541','22405a','296076','419486']
    for i in range(26):
        j=r.randrange(3)
        ax=x+r.randint(-15,14);ay=y-r.randint(20,45)
        dx=r.uniform(-46,54)+2*sin(3*t+i)
        dy=r.uniform(-55,6)
        pts=bez([(x,y-18),(ax,ay-20),(ax+dx*.6,ay+dy-17),(ax+dx,ay+dy+3)],17)
        path(d,pts,cols[j],2)
        p=pts[7:]
        n=r.uniform(3,9)
        unit=np.sin(np.linspace(0,pi,len(p)))
        poly(d,[(a,b-u*n) for (a,b),u in zip(p,unit)]+[(a,b+u*n) for (a,b),u in reversed(list(zip(p,unit)))],cols[j])
        poly(d,[(a,b-u*n) for (a,b),u in zip(p,unit)]+p[::-1],cols[j+1])
        path(d,[(a,b-u*n) for (a,b),u in list(zip(p,unit))[4:]],cols[j+2])
        if i in [1,5,11,19,24]:
            a,b=p[-1]
            for q in range(5):dot(d,a+3*cos(tau*q/5),b+2*sin(tau*q/5),'ff5c7b',2)
            dot(d,a,b,'ffc985',1)
    poly(d,[(x-25,y-31),(x+24,y-31),(x+19,y),(x-19,y)],'191629')
    box(d,x-27,y-34,54,7,'39213d');box(d,x-26,y-35,52,2,'7d3853')
    box(d,x+11,y-34,14,6,'973853')
    poly(d,[(x+12,y-26),(x+22,y-26),(x+17,y-3),(x+9,y-3)],'68213f')


def ledge(im,t,dx=0,dy=0,warm=0,wet=1,on=0,look=0):
    fore=canvas();d=ImageDraw.Draw(fore)
    sy=211+round(dy)
    rail=sill(0) if warm==0 else Image.blend(sill(0),sill(1),sat(warm))
    blit(fore,rail,-100+dx,sy)
    r=random.Random(382)
    for i in range(8):
        xx=round((r.randrange(100,550)+dx-28)%506)
        for j in range(11):box(d,xx+r.randint(-18,13),sy+r.randrange(22),r.randrange(2,17),1,r.choice(['ea597d','944373','ec8b8e']) if i%3 else '6686ac')
    x=round(228+dx);y=sy+10
    # reflections directly beneath the cabinet
    dot(d,x,y+1,'15142d',48,5)
    for k in range(29):
        a=r.randrange(-35,25);b=r.randrange(3,12)
        box(d,x+a,y+b,r.randrange(3,15),1,r.choice(['a94135','713653','ed7142','56254a']))
    blit(im,fore)
    pos=radio(im,t,x,y-23,.353,15,7,0,0,on,88.8 if on else 76.,1,1-(t*2)%1,.8)
    if on:
        light(im,*pos((48,-23,31)),17,9,'42edf0',.44)
        light(im,x+15,y+7,19,5,'61cfec',.36)
    drawcat(im,t,x-94,y+2,warm,look)
    d=ImageDraw.Draw(im)
    plants(d,round(11+dx*1.1),sy+14,t,warm)
    if wet:
        for i in range(15):
            ph=(r.random()+t*2.44)%1
            xx=round((r.randint(-10,535)+dx)%500)
            yy=sy+r.randint(0,19)
            if ph<.46 and not x-145<xx<x+44:
                k=round(1+ph*9)
                c=mix('564568','9bcff4',1-ph*1.5)
                path(d,[(xx-k,yy),(xx-k-2,yy-2-3*sin(ph*6))],c)
                dot(d,xx+2*k,yy-k,c)
                box(d,xx-k,yy+1,k*2,1,c)
        rain(im,t,wet,True)
    return im
def canopy(im,t,dx=0,dy=0):
    d=ImageDraw.Draw(im);x=round(dx*1.45);y=round(dy)
    c='100f22'
    for j in range(3):cable(d,(-40+x,y+12+j*6),(221+x,y-24+j*4),25+j*3,c,1+(j==0))
    poly(d,[(-2,-60),(187+x,-60),(160+x,y-2),(-5,y+25)],c)
    path(d,[(-12,y+22),(157+x,y-3)],'2c1a35',2)
    for i in range(-90,110,26):
        a=round(21-i*.15)+y
        box(d,i+x,a,6,6,c)
    for j in range(9):
        xx=x-40+j*22;yy=y+19-round((xx-x)*.15)
        box(d,xx,yy,2,3,c)
        if j%3==1:
            box(d,xx+1,yy,1,13,c)
            dot(d,xx+1,yy+16,'b14546',4);dot(d,xx+1,yy+16,'ffab56',3)
            dot(d,xx+1,yy+15,'fff1a3',2)
            light(im,xx+1,yy+16,23,21,'ff683a',.65)
    return im
def testwide(t):
    dx=round(68*(1-out(t,-.5,5)))
    im=city(t,dx)
    ledge(im,t,dx)
    canopy(im,t,dx)
    return finish(im)
if __name__=='__main__':
    save_test(testwide(.04),'wide0')
    save_test(testwide(3.3),'wide1')

