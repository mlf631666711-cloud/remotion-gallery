from common import *
# Plates run beyond both sides of the camera gate.
SW=740
def cable(d,a,b,sag,c,size=1):
    x,y=a;u,v=b
    path(d,[(lerp(x,u,k/80),lerp(y,v,k/80)+4*sag*(k/80)*(1-k/80)) for k in range(81)],c,size)
def fence(d,x,y,w,h,c,p=9):
    box(d,x,y,w,1,c);box(d,x,y+3,w,1,c)
    for i in range(x,x+w,p):box(d,i,y,1,h,c)
def pole(d,x,y,s=1):
    c='181933';cc='262342'
    box(d,x-3,y,7,239,c)
    box(d,x-4,y,1,239,'353154')
    for i,w in [(7,15),(21,24),(25,24),(52,15),(58,13)]:
        box(d,x-w,y+i,w*2,2,c)
        for k in (x-w+2,x+w-4):
            box(d,k,y+i-6,2,6,c);box(d,k-1,y+i-4,4,2,c)
    for j in (x+5,x-13):
        box(d,j,y+34,9,17,c);box(d,j+1,y+35,3,14,cc);box(d,j-1,y+35,11,2,c)
        path(d,[(j+3,y+34),(j+3,y+30),(x,y+22)],c)
    box(d,x-6,y+77,5,18,c)
    box(d,x-5,y+80,3,11,'a54761')
    for i in range(3):box(d,x-5,y+81+i*4,3,1,c)
    for k in (2,18,32,55,64,101,109,153):box(d,x-4,y+k,9,2,cc)
def tower(d,x,y,night):
    iron='433050';sh='493056';line='e95164';hot='ffc17a';alt='ff785a'
    # steel broadcasting tower
    for dx in (0,):
        box(d,x+dx-1,y+1,3,74,iron)
        for i in range(1,39,5):box(d,x+dx-1,y+i,3,2,alt if i<25 else 'aa4156')
    for i,h in [(15,2),(20,1),(26,4),(35,3),(40,4)]:
        box(d,x-h,y+i,h*2+1,4,iron);box(d,x-h,y+i,h*2+1,1,alt)
    for i in range(0,10):
        y0=y+41+10*i
        w=round(3+(i/3.1)**2*2.7)
        w1=round(3+((i+1)/3.1)**2*2.7)
        for sign in [-1,1]:
            path(d,[(x+sign*w,y0),(x+sign*w1,y0+10)],iron,3)
            path(d,[(x+sign*(w+1),y0),(x+sign*(w1+1),y0+10)],line,1)
            path(d,[(x+sign*w,y0),(x-sign*w1,y0+10)],sh,2)
            path(d,[(x+sign*w,y0),(x-sign*w1,y0+10)],alt)
            dot(d,x+sign*w,y0,hot)
        box(d,x-w,y0,w*2+1,1,iron)
    for dy,w,h in [(44,7,9),(81,14,11),(96,10,3)]:
        yy=y+dy
        box(d,x-w,yy,w*2+1,h,sh);box(d,x-w-2,yy,2*w+5,2,iron)
        box(d,x-w-1,yy-1,w*2+3,1,alt);box(d,x-w,yy+h-1,w*2+1,1,hot)
        for u in range(x-w,x+w,3):box(d,u,yy+3,2,max(1,h-6),hot if u%2 else 'ff5965')
    dot(d,x,y,'ff7286',2);dot(d,x,y,'fff4cf')
def building(d,r,x,y,w,h,pal,win,near=False):
    front,side,sh,trim=pal
    e=min(w//3,r.randint(5,16))
    box(d,x,y,w,h,front);box(d,x+w-e,y,e,h,side)
    box(d,x,y,w,2,trim);box(d,x+w-e,y,1,h,sh)
    if r.random()<.8:
        a=r.randint(2,max(3,w//2-2));q=r.randint(3,11)
        box(d,x+a,y-q,w//3,q,side)
        box(d,x+a,y-q,w//3-3,q,front)
        box(d,x+a,y-q,w//3,1,trim)
    for k in range(r.randrange(4)):
        a=x+r.randrange(w);q=r.randint(4,15)
        box(d,a,y-q,1,q,side)
        if q>11:dot(d,a,y-q,'ff5775')
    if near:fence(d,x+1,y-6,w-2,7,sh,6)
    ww=r.randint(2,4) if not near else r.randint(4,7)
    hh=r.randint(2,4) if not near else r.randint(5,8)
    gap=r.randint(1,3) if not near else 3;gapy=r.randint(2,5)
    for v in range(y+5,y+h-hh,gapy+hh):
        if near:box(d,x,v-2,w-e,1,sh)
        active=r.random()<.52
        for u in range(x+2,x+w-ww,ww+gap):
            light=r.random()<(.54 if active else .11)
            c=r.choice(win) if light else sh
            if u>x+w-e-ww:c=mix(c,side,.54)
            box(d,u,v,ww,hh,c)
            if near or r.random()<.24:
                box(d,u,v+1,ww,1,mix(c,trim,.55))
                box(d,u+ww//2,v,1,hh,side)
        if r.random()<.12 and not near:box(d,x+2,v,w-e-4,1,r.choice(win))
    if near:
        box(d,x+w-e+3,y+2,2,h-2,sh);box(d,x+w-e+3,y+2,1,h-2,trim)
        for i in range(0,h-16,13):box(d,x+w-e+2,y+7+i,4,2,sh)
@lru_cache(4)
def farlayer(awake):
    r=random.Random(16)
    im=canvas(SW,H)
    d=ImageDraw.Draw(im)
    # staggered atmospheric silhouettes
    for i,b in enumerate([('506398','495893','686195'),('41548c','41467e','48477d')]):
        x=-10
        while x<SW:
            w=r.randint(8,23);y=round(135+sin(x*.041)*8+r.randint(-25,10)+i*12)
            if 200<x<430:y+=9
            c=r.choice(b)
            if awake:c=mix(c,'70285f',.33)
            box(d,x,y,w,270-y,c)
            box(d,x+2,y-3,w-6,4,c);box(d,x+1,y-r.randint(3,13),1,15,c)
            box(d,x+w-3,y,3,270-y,mix(c,'211f53',.29))
            for _ in range(25):
                box(d,x+r.randint(1,w-3),y+r.randint(3,58),r.randrange(1,4),r.randrange(1,3),r.choice(['a9d0da','8783c2','ef8da6','e9be8d',c]))
            x+=w+1
    return im
@lru_cache(4)
def towerlayer(awake):
    r=random.Random(71);im=canvas(SW,H);d=ImageDraw.Draw(im)
    for x,y,w in [(125,78,32),(163,103,36),(196,120,31),(255,101,30),(304,125,18),(351,114,29),(370,132,47),(462,93,32),(505,59,34),(586,78,47),(643,74,38)]:
        building(d,r,x,y,w,244-y,('374579','303665','393c71','6a70a1'),('d28596','796fb6','ffbd9e','9ed3df','5c94ab'))
    tower(d,420,20,awake)
    return im
@lru_cache(2)
def midlayer():
    im=canvas(SW,H);d=ImageDraw.Draw(im)
    r=random.Random(38)
    for x,y,w in [(0,60,72),(90,112,48),(155,75,52),(208,130,29),(276,151,47),(332,155,33),(403,144,46),(449,122,45),(502,97,33),(567,72,52),(611,121,36),(650,45,77)]:
        building(d,r,x,y,w,248-y,('28315c','252850','191f46','59577c'),('df7e8b','6560a8','eca783','83e2ef','4989aa'),True)
        if x in (155,502):
            for u in (x+1,x+w-12):
                box(d,u,y+3,2,41,'335079');box(d,u,y+3,1,34,'54fffe')
    # luminous rooftop fish sign
    x,y=218,112
    box(d,x+4,y,3,24,'291d47');box(d,x+34,y,3,24,'291d47')
    box(d,x-1,y-2,43,22,'251e4a')
    d.rounded_rectangle((x,y,x+40,y+17),3,fill=col('713759'),outline=col('fc5180'))
    poly(d,[(x+6,y+5),(x+6,y+13),(x+12,y+9)],'ff97a1')
    dot(d,x+20,y+9,'ff97a1',8,4);dot(d,x+24,y+8,'7b2e59')
    for i in range(3):dot(d,x+31+i*2,y+8-i*2,'ffbdc1')
    for k in range(2):
        x=355+k*120
        pole(d,x,115-17*k)
    for j in range(4):
        cable(d,(100,107+j*4),(355,123+j*5),14+j*3,'282548')
        cable(d,(355,123+j*5),(475,105+j*6),5+j,'242446')
        cable(d,(475,105+j*6),(683,82+j*8),17+j,'252746')
    return im
@lru_cache(2)
def tracks():
    im=canvas(SW,H);d=ImageDraw.Draw(im)
    box(d,0,183,SW,87,'171932')
    for i in range(0,SW,55):
        box(d,i+5,199,45,32,'252452')
        for j in range(i+6,i+50,5):box(d,j,201,3,8,'c4646d' if j%2 else '594377')
        poly(d,[(i-2,195),(i+18,195),(i+6,211),(i+6,250),(i-2,250)],'1b1936')
    for j,c in enumerate(['864461','181834','352749','382947','8e5067','231c3c','1c1a33','362744','27213f','27213f','181832','17152d','18182f','492f54']):
        box(d,0,183+j,SW,1,c)
    for i in range(0,SW,11):
        box(d,i,187,3,6,'14172b');dot(d,i+1,187,'bf6073')
        if i%44==0:box(d,i,195,13,2,'f39b77')
    fence(d,0,175,SW,9,'191c34',18)
    return im
@lru_cache(1)
def traincar():
    im=canvas(1050,44);d=ImageDraw.Draw(im)
    r=random.Random(53)
    for i in range(8):
        x=3+131*i
        box(d,x-3,17,6,21,'181938')
        for u in (x+11,x+101):
            box(d,u,38,17,5,'17162b')
            for v in (u,u+12):dot(d,v,40,'161630',3)
        box(d,x+18,5,31,4,'343055');box(d,x+78,5,31,4,'343055')
        d.rounded_rectangle((x,8,x+127,40),4,fill=col('5c597a'),outline=col('24213e'))
        box(d,x+4,9,120,1,'b992aa')
        box(d,x+1,13,126,16,'2a2a50');box(d,x+1,32,126,3,'38a1ae');box(d,x+1,35,126,1,'65d8db')
        box(d,x+1,38,125,2,'2e2b4d')
        for k in range(3):
            xx=x+5+42*k
            box(d,xx,12,12,26,'333353');box(d,xx+1,12,10,25,'696988')
            box(d,xx+2,15,8,11,'ffbc83')
            box(d,xx+5,13,1,24,'242544')
            box(d,xx+16,15,20,11,'efa878');box(d,xx+16,16,20,6,'ffda92')
            for z in range(r.randint(1,4)):
                u=r.randrange(16,34);v=r.randrange(18,24)
                dot(d,xx+u,v,'74405a',2);box(d,xx+u-2,v+2,5,26-v,'68405f')
            box(d,xx+25,14,1,13,'352740')
        if not i:
            box(d,1,14,14,15,'202541')
            box(d,3,16,9,10,'817384')
            box(d,1,31,10,4,'ffd391')
    return im
@lru_cache(1)
def foreground():
    im=canvas(SW,H);d=ImageDraw.Draw(im)
    r=random.Random(544)
    for x,y,w in [(10,32,86),(94,87,65),(527,117,62),(553,57,71),(620,40,72),(695,25,53)]:
        building(d,r,x,y,w,248-y,('232346','171833','13162e','44416d'),('f06469','ffaa66','7165aa','588697','2e456a'),True)
        for j in range(y+11,233,24):
            box(d,x-2,j,w-10,5,'161731');box(d,x-2,j,w-10,1,'774465')
            fence(d,x-2,j-6,w-10,6,'171835',6)
    # suspended vertical neon
    for v in (74,132):
        box(d,519,v,47,4,'151832')
    x,y=520,60
    box(d,x-3,y-3,31,87,'141632')
    box(d,x,y,26,80,'234660')
    box(d,x-1,y,2,80,'457b97')
    d.rounded_rectangle((x+2,y+1,x+24,y+78),3,fill=col('1d294e'),outline=col('63dee4'))
    dot(d,x+13,y+14,'5af6eb',7);dot(d,x+16,y+11,'1d294e',6)
    star(d,x+18,y+12,2,'fff899')
    drawcn(d,x+5,y+27,'夜','94fff0',17,0,True)
    drawcn(d,x+5,y+47,'航','94fff0',17,0,True)
    for j in range(3):box(d,x+8+j*4,y+69,2,3,'58eae7')
    box(d,516,148,36,14,'271936')
    box(d,517,149,34,12,'a3325c')
    label(d,520,151,'88.8','ffcc97',1,3)
    # lights on fire escape
    for i in range(4):
        u=564;v=82+i*24
        box(d,u,v,28,14,'8b3c5a');box(d,u+1,v,26,9,'ff8a64');box(d,u+2,v,25,2,'ffcb77')
        for a in range(5):box(d,u+a*6,v,2,14,'361e3a')
        fence(d,u-3,v+6,31,8,'171635',6)
    pole(d,117,50);pole(d,585,30)
    for i in range(6):
        cable(d,(117,56+7*i),(-50,22+4*i),15+i,'191833',1+(i==4))
        cable(d,(585,39+7*i),(365,165+6*i),15+i*2,'191835',1+(i==3))
    for u in [0,1,2,3]:
        cable(d,(585,50+u*5),(407,-9+u*2),9+u*5,'1a1938',1+(u==1))
    return im
@lru_cache(1)
def rainclouds():
    bg=gradient([(0,'101742'),(61,'243669'),(108,'514d89'),(153,'c4778c'),(185,'6f5692'),(270,'493a76')],SW,270,2,2)
    r=random.Random(85);d=ImageDraw.Draw(bg)
    for i in range(150):
        x=r.randint(0,SW);y=r.randint(0,141);sz=r.randrange(3,52)
        color=mix(bg.getpixel((x,y)),'8970a4' if i%3==0 else '151e50',.14)
        box(d,x,y,sz,2,color)
        for j in range(7):
            dot(d,x+r.randrange(sz),y-r.randrange(4),color,r.randint(5,20),r.randint(1,5))
    light(bg,275,129,124,55,'c63f68',.25)
    light(bg,480,125,155,72,'286aee',.22)
    return bg
def rain(im,t,weight=1,near=False):
    r=random.Random(10 if near else 16)
    top=canvas();d=ImageDraw.Draw(top)
    for i in range(65 if near else 480):
        s=r.uniform(240,440) if near else r.uniform(90,260)
        y=(r.random()*298+t*s)%298-24;x=(r.random()*510-t*s*.14)%510-8
        h=round(s*(.042 if near else .028))
        a=(r.randint(24,84) if not near else r.randint(28,65))*weight
        path(d,[(x,y),(x-round(h*.14),y+h)],(142,189,246,int(a)))
    blit(im,top)
def city(t,dx=0,awake=False,sky=None,train=True):
    ox=lambda k:round(-110+k*dx)
    im=rainclouds().crop((-ox(.08),0,W-ox(.08),H)) if sky is None else sky.copy()
    blit(im,farlayer(awake),ox(.12),0)
    blit(im,towerlayer(awake),ox(.18),0)
    tx=420+ox(.18)
    pulse=.4+.6*max(0,sin(t*tau*1.42))**2
    light(im,tx,21,15,17,'ff4541',pulse);light(im,tx,97,29,44,'ff4327',.35)
    light(im,tx,63,14,17,'fa5332',.47)
    blit(im,midlayer(),ox(.27))
    if not awake:
        light(im,190,138,181,68,'624995',.24)
    xtrain=round(466-418*(t-.05)+.45*dx)
    if train and -1050<xtrain<480:
        blit(im,traincar(),xtrain,140)
    blit(im,tracks(),ox(.45))
    if train and -1050<xtrain<480:
        light(im,xtrain,172,38,18,'ffbd70',1.15)
        light(im,240,163,302,24,'fc6633',.19*ease(470-xtrain,0,390)*ease(xtrain,-1050,-540))
    if not awake:rain(im,t)
    blit(im,foreground(),ox(.73),0)
    light(im,ox(.73)+533,102,36,65,'2fe1f9',.36)
    light(im,ox(.73)+533,154,28,19,'eb4279',.45)
    light(im,ox(.27)+240,120,42,24,'fe4271',.57)
    light(im,ox(.27)+160,108,23,42,'329fff',.43)
    light(im,ox(.73)+574,132,51,107,'da494a',.28)
    return im
if __name__=='__main__':
    save_test(finish(city(1,20)),'city')

