from common import *
from radio import radio
from horizon import paints, nightfx, mapnoise, meteor
@lru_cache(6)
def letter(ch):
    w={'夜':17,'航':18,'F':11,'M':15}[ch]
    a=Image.new('L',(w,17))
    d=ImageDraw.Draw(a)
    def b(x,y,w,h):d.rectangle((x,y,x+w-1,y+h-1),fill=255)
    if ch=='夜':
        b(7,0,3,2);b(0,2,17,2)
        b(4,4,3,2);b(3,6,3,1);b(2,7,3,1);b(1,8,4,1);b(0,9,4,2)
        b(2,9,3,8)
        b(9,4,3,2);b(8,6,3,2);b(7,8,3,1);b(6,9,3,2)
        b(10,5,6,2);b(14,7,2,2);b(13,9,2,2);b(12,11,2,1)
        b(10,8,2,2)
        b(8,10,2,2);b(9,11,2,2);b(10,12,3,2)
        b(8,13,3,2);b(6,14,3,2);b(5,15,3,2)
        b(12,13,3,2);b(14,14,2,2);b(15,15,2,2)
    if ch=='航':
        b(3,0,3,2);b(1,2,7,2);b(1,3,2,12);b(0,14,2,3);b(6,3,2,13);b(4,15,3,2)
        b(4,5,1,2);b(4,10,1,2);b(0,8,9,2)
        b(12,0,3,3);b(9,2,9,2)
        b(10,6,6,2);b(10,6,2,8);b(9,13,2,3);b(8,15,2,2)
        b(14,6,2,10);b(15,15,3,2);b(17,13,1,3)
    if ch=='F':
        b(0,1,11,3);b(0,1,4,16);b(2,7,8,3)
    if ch=='M':
        b(0,1,4,16);b(11,1,4,16)
        for i in range(4):
            b(3+i,1+i*2,3,5);b(9-i,1+i*2,3,5)
        b(6,8,3,4)
    return a
@lru_cache(6)
def mark(ch):
    alpha=np.asarray(zoom(letter(ch),3))
    m=np.zeros((67,alpha.shape[1]+23),dtype='uint8')
    for k,row in enumerate(alpha):
        x=5+(50-k)//6
        m[k+4,x:x+len(row)]=row
    sh=m.copy()
    for i in range(1,6):
        sh=np.maximum(sh,np.roll(m,(i,-(i//3)),(0,1)))
    outline=cv2.dilate(sh,np.ones((7,7),np.uint8))
    im=canvas(m.shape[1],m.shape[0])
    im.paste(col('171139'),mask=Image.fromarray(outline))
    im.paste(col('c13d59') if ch in 'FM' else col('9b4768'),mask=Image.fromarray(sh))
    c=gradient([(0,'ffe689'),(21,'ffbd44'),(44,'ff732f'),(55,'ff612f')] if ch in 'FM' else [(0,'fffdc8'),(32,'fff8bc'),(50,'ffcc80')],im.width,im.height,3)
    im.paste(c,mask=Image.fromarray(m))
    edge=np.maximum(0,m.astype(int)-np.roll(m,2,axis=0)).astype('uint8')
    im.paste(col('fff9ae') if ch in 'FM' else col('fffede'),mask=Image.fromarray(edge))
    return im
@lru_cache(1)
def subline():
    im=canvas(204,32);d=ImageDraw.Draw(im)
    for k,ch in enumerate('把城市调成海'):
        x=22+28*k
        drawcn(d,x+1,6,ch,'1b1037',20,0,True)
        drawcn(d,x,5,ch,'ffeab9',20,0,True)
    for x in (6,195):star(d,x,15,3,'ff9954')
    return im
def draw_title(im,t):
    d=ImageDraw.Draw(im)
    for i,(key,x) in enumerate(zip('夜航FM',[246,301,363,400])):
        u=ramp(t,27.1+i*.09,27.71+i*.09)
        if not u:continue
        q=1-(1-u)**3
        y=round(91+25*(1-q)-6*sin(q*pi))
        a=mark(key)
        crop=a.crop((0,0,a.width,round(q*a.height)))
        blit(im,crop,x+round(47*(1-q)),y)
    if t>27.56:
        u=out(t,27.56,28.38)
        for i,ch in enumerate('NIGHTWAVE'):
            if u*9<i:break
            label(d,286+i*17,74+round(4*(1-u)),ch,'97f7ef',2)
        for x in [268,444]:
            for j in range(5):
                h=max(1,round((2+3*(2-abs(j-2)))*(.70+.34*sin(t*15+j*1.93))*u))
                box(d,x+j*3-6,80-h,2,h*2+1,'67eae6')
    if t>28:
        a=subline()
        u=ease(t,28,28.66)
        blit(im,a.crop((0,0,round(u*a.width),a.height)),254,162+round((1-u)*4))
    for x,y,t0 in [(260,96,27.5),(455,145,28.04),(340,134,29.55),(449,91,30.71)]:
        f=bell(t,t0,.16)
        if f>.01:
            star(d,x,y,f*8,'fffaae','fffefa')
            light(im,x,y,22,22,'ffb548',f*.73)
def brand_bg(t):
    im,cx=paints(t,555,26+(t-26)*2.8)
    # Starglow and horizon of the final shot
    b=gradient([(0,'0b0d30'),(75,'20174e'),(140,'452363'),(203,'b24372'),(231,'fe8264')],W,H,2)
    im=Image.blend(im,b,.62)
    light(im,137,143,142,125,'405ee4',.5)
    light(im,362,129,148,90,'401235',.24)
    light(im,70,235,277,58,'fc633d',.48)
    d=ImageDraw.Draw(im)
    r=random.Random(877)
    for i in range(144):
        x=(r.randrange(510)-(t-26)*(i%6+1)*.7)%510
        y=r.randint(0,225)
        cc=r.choice(['91abcd','79b4da','ff9781','f3b878'])
        if (250<x<470 and 52<y<200):continue
        a=sin(i+3.3*t)
        star(d,x,y,round(a**6*(i%4==1)*2),cc)
    meteor(im,412,-15,173,t,26.32,.74,.4)
    meteor(im,250,3,125,t,29.1,.88,.39)
    return im
def endcard(t):
    im=brand_bg(t)
    u=ramp(t,26,27.75)
    q=1-(1-u)**3
    x=130+106*(1-q);y=150+28*(1-q)-12*sin(q*pi)+2.7*sin(t*2.71)
    yaw=17+77*(1-u)**2.65+3*sin(t*1.95)
    roll=-6+20*(1-q)-2*sin(t*1.75)
    pitch=8+6*(1-q)+2*cos(t*1.7)
    scale=.916+.45*(1-q)
    pos=radio(im,t,x,y,scale,yaw,pitch,roll,0,1,88.8,1,.5+.5*cos(2*t*tau),eve=.44,extension=82.)
    light(im,*pos([48,-23,32]),53,28,'18ffea',.17)
    light(im,*pos([-8,46,30]),9,10,'2dfcec',.65)
    ax,ay=pos([-125.05,-135.78,-17.])
    star(ImageDraw.Draw(im),ax,ay,4+2*sin(t*6),'ffec81','fffde6')
    light(im,ax,ay,19,19,'f5da92',.79)
    # Rippling reflections under the suspended product
    y0=229;xx=X[y0:];yy=Y[y0:]-y0
    n=mapnoise()
    vx=cv2.remap(n,(xx*.88+t*21),(yy*2.68-t*6),cv2.INTER_LINEAR,borderMode=cv2.BORDER_WRAP)
    vy=cv2.remap(n,(xx+.2*t*33),(yy*2.25-t*10),cv2.INTER_LINEAR,borderMode=cv2.BORDER_WRAP)
    ref=cv2.remap(np.asarray(im),np.round(xx+vx*8),np.round(229-yy*1.4+vy*4),cv2.INTER_NEAREST,borderMode=cv2.BORDER_REFLECT)
    surface=gradient([(0,'cf5e80'),(5,'54296b'),(13,'321d57'),(33,'15133b')],W,H-y0,2)
    delta=np.maximum(0,vx+vy-1.18)*np.array([36,22,12])[:,None,None]
    water=np.asarray(surface)*.62+ref*.53+delta.transpose(1,2,0)
    im.paste(arrim(water),(0,y0))
    d=ImageDraw.Draw(im)
    for j in range(3):
        r=((t-26)*.55+j/3)%1
        a=round(r*155);b=round(19*r)
        if not a*b:continue
        c=mix('ffbb69','331f57',r)
        d.arc((round(x)-a,238-b,round(x)+a,238+b),2,168,fill=col(c))
    if t<27.55:
        r=random.Random(850)
        for n in range(109):
            f=t-26-r.uniform(0,.54)
            vx=r.uniform(40,176)*(-1)**n
            vy=r.uniform(61,190)
            xx=205+vx*(f+.34)
            yy=y0-vy*f+185*f*f
            size=r.uniform(.4,1.9);c=r.choice(['fff5aa','ffbf77','ffdb86','7ce4f2'])
            if 0<f<1.08 and yy<y0:
                star(d,xx,yy,size*(1-f),c)
                if n%11==8:star(d,xx,yy,size*2*(1-f),'ffffbf')
        light(im,194,226,169,24,'ffca59',bell(t,26.35,.28)*.66)
    draw_title(im,t)
    return im
if __name__=='__main__':
    for t in [26.2,26.97,27.64,28.75,30.5]:
        save_test(finish(endcard(t)),f'b{t}',2 if t>28 else 1)

