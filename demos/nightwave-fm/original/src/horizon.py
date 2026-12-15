from common import *
# The camera tilts through a continuous hand-directed sky, from sealevel up to the stars.
LEVEL=585
SW=840
def noise(h,w,sx,sy,seed):
    rng=np.random.default_rng(seed)
    u=rng.standard_normal((max(2,round(h/sy)),max(2,round(w/sx)))).astype('float32')
    return cv2.resize(u,(w,h),interpolation=cv2.INTER_CUBIC)
@lru_cache(1)
def atmosphere():
    h=LEVEL+50;w=SW
    bg=gradient([(0,'090f2b'),(100,'101040'),(224,'222063'),(274,'333689'),(334,'6052b5'),(397,'bd649f'),(429,'f27a94'),(483,'ff9167'),(530,'ffc362'),(566,'ffdc8b'),(585,'fff1ad')],w,h,2,1)
    y,x=np.mgrid[:h,:w]
    a=np.asarray(bg).astype('float32')
    # Broken, dusty arms of the Milky Way
    n=sum(noise(h,w,k,k*.7,107+k)*k**.24*.24 for k in [2,5,12,29,51,80])
    dev= (y-235+(x-w*.53)*.42+20*np.sin(x/79))
    amt=np.exp(-np.abs((dev+n*6)/54)**1.32)
    shine=np.clip(amt*(1.25+.45*n),0,1.91)*np.clip((388-y)/109,0,1)
    shine=np.round(shine*10)/10
    a+=shine[...,None]*np.array([40,33,63])
    a+=(np.exp(-((dev-61)/41)**2)*np.clip((370-y)/75,0,1)*np.clip((n+2)*.29,0,1))[...,None]*np.array([35,4,38])
    aur=np.exp(-np.abs((y-265+23*np.cos(x/110)+x*.23)/25))
    a+=np.clip(aur*(1.+noise(h,w,2,64,76)*.19),0,2)[...,None]*np.array([1,32,39])
    im=arrim(a)
    d=ImageDraw.Draw(im)
    r=random.Random(812)
    for i in range(5150):
        x=r.randrange(w);y=r.randrange(405)
        if i>1900 and r.random()>.8*amt[y,x]:continue
        k=r.random()**3*min(1,(410-y)/70)
        c=r.choice(['ffedb0','b7fbff','cab7ff','ffa499','c9fcff'])
        dot(d,x,y,mix(im.getpixel((x,y)),c,.12+.84*k))
    for j in range(85):
        x=r.randrange(w);y=r.randrange(372)
        c=r.choice(['ff93a1','a1edff','ffe6ad'])
        star(d,x,y,r.choice((1,1,1,1,2)),c)
        dot(d,x,y,'ffface')
        light(im,x,y,r.choice([4,7,9]),7,c,.33)
    light(im,452,538,240,135,'ff922c',.53)
    return im
def cloud(im,seed,groups,pal,sign=1,depth=.8):
    # clustered forms with several octaves of smaller lobes
    x0=int(min(x-1.6*w for x,y,w,h in groups)-8);x1=int(max(x+1.6*w for x,y,w,h in groups)+8)
    y0=int(min(y-1.6*h for x,y,w,h in groups)-9);y1=int(max(y+1.6*h for x,y,w,h in groups)+9)
    w=x1-x0;h=y1-y0
    r=random.Random(seed)
    mask=np.zeros((h,w),np.uint8)
    internal=np.zeros_like(mask)
    def orb(ar,x,y,a,b):
        cv2.ellipse(ar,(round(x-x0),round(y-y0)),(max(1,round(a)),max(1,round(b))),0,0,360,1,-1)
    for x,y,a,b in groups:
        orb(mask,x,y,a,b)
        for i in range(32):
            theta=r.uniform(0,tau)
            k=r.uniform(.12,.46)
            u=x+a*cos(theta)*(.81+r.random()*.23);v=y+b*sin(theta)*(.76+r.random()*.21)
            orb(mask,u,v,k*a,k*b)
            if i%3==0:orb(internal,u,v,k*a*1.3,k*b*1.12)
            for j in range(5):
                f=r.uniform(0,tau);m=r.uniform(.11,.51)
                orb(mask,u+cos(f)*k*a*.93,v+sin(f)*k*b*.91,k*a*m,k*b*m)
        for i in range(5):
            orb(internal,x+r.uniform(-.85,.78)*a,y+r.uniform(-.62,.59)*b,a*r.uniform(.2,.51),b*r.uniform(.24,.6))
    y,x=np.mgrid[:h,:w]
    dx=sign
    def inset(a,x,y):return np.roll(a,(y,x),(0,1))==0
    k=np.zeros_like(mask,dtype=int)
    # layered light from the horizon, pink tops, violet bases
    k+=inset(mask,-dx*round(24*depth),round(19*depth))*2
    k+=inset(mask,-dx*round(12*depth),round(10*depth))
    k+=inset(mask,-dx*round(5*depth),round(4*depth))
    k+=inset(mask,-dx,1)
    k+=(internal>0)*inset(internal,-dx*5,5)
    k+=((np.roll(mask,-max(1,int(3*depth)),axis=0)==0)&(k<2))*2
    v=noise(h,w,18,7,29+seed)
    k+=(v>1.1).astype('i')
    k-=((k<4)&(v<-.65)).astype('i')
    m=np.array([col(c) for c in pal],dtype='uint8')[np.clip(k,0,len(pal)-1)]
    c=Image.fromarray(np.dstack([m,mask*255]))
    blit(im,c,x0,y0+LEVEL)
def wisps(im,seed,groups,colors):
    r=random.Random(seed);d=ImageDraw.Draw(im)
    for x,y,w in groups:
        y+=LEVEL
        for i in range(12):
            colr=r.choice(colors)
            u=x+r.randrange(-w,w);v=y+r.randrange(-5,6)
            box(d,u,v,r.randint(4,w),r.choice((1,1,2,2,3)),colr)
            for j in range(3):dot(d,u+r.randrange(w//2),v,colr,r.randint(3,13),r.choice([1,1,2]))
@lru_cache(1)
def cloudplates():
    a=canvas(SW,LEVEL+50);b=canvas(SW,LEVEL+50);c=canvas(SW,LEVEL+50)
    wisps(a,243,[(262,-139,44),(479,-125,43),(521,-96,32),(158,-184,65),(672,-158,63)],['fb9290','fa9491','fb9b88','ffab8a'])
    wisps(a,25,[(339,-74,47),(440,-54,27),(556,-76,40),(407,-99,25),(453,-87,16)],['ffbd80','ffc97d','ffce88'])
    # upper clouds in violet twilight
    for i,(x,y,w,h) in enumerate([(603,-299,81,18),(705,-245,91,38),(112,-223,97,46),(193,-203,74,28),(309,-207,47,10),(580,-198,66,13)]):
        pal=['68499e','8250a2','9857ad','af61ac','de73ac','f487a9'] if y>-285 else ['443b8b','4b4396','544a9c','6556a9','7358ba','9561c6']
        cloud(a,32+i,[(x,y,w,h)],pal,-1 if x>450 else 1)
    for i,(x,y,w,h) in enumerate([(117,-61,92,18),(210,-63,71,23),(324,-36,58,11),(354,-31,36,9),(520,-21,54,12),(583,-65,32,18),(560,-53,21,13),(627,-92,33,31)]):
        cloud(a,14+i,[(x,y,w,h)],['ee7882','f48683','ff9782','ffa06d','ffc16d','ffde88'],1 if x<440 else -1,.41)
    pal=['8a5198','ac5890','ca5e87','ef7082','ff936b','ffdb84']
    cloud(b,41,[(76,-80,130,80),(133,-122,42,45),(202,-85,49,42),(245,-53,57,28),(291,-35,50,14),(344,-18,39,9)],pal,1,1.28)
    cloud(b,132,[(705,-67,102,63),(649,-73,36,37),(626,-52,36,33),(574,-30,46,18),(519,-14,45,11)],pal,-1,1.25)
    pal=['5b4189','67418c','884b96','a45398','e2648e','ff9777']
    cloud(c,32,[(73,-40,122,63),(186,-47,61,27),(224,-26,61,19),(286,-13,49,10),(338,-7,36,7)],pal,1,.8)
    cloud(c,43,[(736,-52,74,64),(655,-33,48,29),(599,-17,31,13),(561,-7,42,7)],pal,-1,.85)
    wisps(c,54,[(252,-25,37),(145,-53,48),(658,-48,34),(565,-19,26)],['d65e86','ec6782','ff8b75'])
    wisps(b,23,[(358,-17,22),(479,-14,36),(401,-6,41)],['f68b62','ff9959','ffb769'])
    return a,b,c


def meteor(im,x0,y0,sz,t,t0,dur=1,angle=.35):
    p=(t-t0)/dur
    if not 0<p<1.55:return
    d=ImageDraw.Draw(im)
    p=min(1.55,p)
    for k in range(40,0,-1):
        u=p-k*.013
        if not 0<u<1:continue
        x=x0-u*sz;y=y0+u*sz*angle
        if 0<=x<W and 0<=y<H:
            c=mix('858ed4','ffecbc',(1-k/40)**2)
            path(d,[(x,y),(x-.013*sz,y+.013*sz*angle)],mix(im.getpixel((int(x),int(y))),c,(1-k/42)*.99))
    if p<=1:
        x=x0-p*sz;y=y0+p*sz*angle
        star(d,x,y,round(3*sin(p*pi)),'ffefad');light(im,x,y,13,11,'ff9370',.75*sin(p*pi))
def nightfx(im,t,offx,offy):
    d=ImageDraw.Draw(im)
    r=random.Random(75)
    for i in range(109):
        x=round(r.uniform(135,789)-offx)
        y=round(r.uniform(42,375)-offy)
        q=sin(i*4.72+t*(1.8+.08*(i%31)))
        v=r.choice([1,1,1,1,2,4]);c=r.choice(['ffefac','ffc496','89e9ff','eff5ff'])
        if 0<=x<W and 0<=y<H and q>.37:
            n=round((q-.37)*v)
            star(d,x,y,n,c)
def paints(t,hz=157,dx=0,sun=True,moon=False):
    left=round(168+dx);top=LEVEL-round(hz)
    im=atmosphere().crop((left,top,left+W,top+H))
    d=ImageDraw.Draw(im)
    cx=452-left;cy=hz-45
    if sun and cy<H+65:
        dot(d,cx,cy,'ffe376',38)
        dot(d,cx,cy,'ffffb8',36)
        dot(d,cx,cy-1,'fffecd',35,34)
        light(im,cx,cy,82,78,'ffdc55',.41)
    if hz>245:nightfx(im,t,left,top)
    if moon:
        x,y=left*-1+311,top*-1+182
        dot(d,x,y,'fde27e',22)
        dot(d,x,y,'fff9b9',21)
        light(im,x,y,70,70,'ffe286',.4)
    for k,a in enumerate(cloudplates()):
        l=round(left+dx*.1*k-(k+1)*1.6*(t-11))
        blit(im,a.crop((l,top,l+W,top+H)))
    if 0<cy<270:
        light(im,cx,cy+12,131,81,'ff9b37',.42)
    return im,cx
@lru_cache(None)
def islands():
    im=canvas(820,92);d=ImageDraw.Draw(im);r=random.Random(46)
    for x,w,h,c in [(151,244,23,'975482'),(492,260,21,'9b5685'),(548,189,27,'604477'),(125,190,32,'5c437b'),(155,102,22,'38376a'),(620,133,22,'39356b')]:
        roof=[(i,round(90-(h*(.12+.88*sin((i-x)/w*pi))*(.89+.14*sin(i/13)+.18*cos(i/27)))+r.uniform(-1,1))) for i in range(x,x+w)]
        poly(d,roof+[(x+w,91),(x,91)],c)
        for j in range(w//4):
            a,b=r.choice(roof)
            box(d,a,b-r.randint(0,4),r.randint(1,5),6,c)
            if j%4==1:box(d,a,b+1,2,1,'ffa069')
    # tiny lighthouse
    x=229;y=57
    poly(d,[(x-4,80),(x-3,56),(x+2,56),(x+5,80)],'362452')
    box(d,x,y,2,16,'f78a66');box(d,x-4,y+9,8,3,'572c54')
    box(d,x-5,y-2,11,3,'38214d');box(d,x-3,y-8,7,6,'4d274b')
    box(d,x-2,y-7,5,4,'fff993')
    poly(d,[(x-5,y-8),(x,y-13),(x+5,y-8)],'38214d')
    box(d,x,y-17,1,6,'44214a')
    return im
@lru_cache(1)
def mapnoise():
    n=noise(512,768,19,2,1338)+noise(512,768,7,1,18)*.36+noise(512,768,49,6,175)*.64
    return n
def ocean(im,t,hz,cx,dx=0,blue=0,shadow=0):
    if hz>=H:return
    d=ImageDraw.Draw(im);hz=round(hz)
    px=round(168+dx*1.23)
    blit(im,islands(),-px,hz-91)
    light(im,229-px,hz-39,18,10,'ff963e',.3+.65*max(0,sin(t*3.14))**6)
    y=Y[hz:]-hz;x=X[hz:]
    z=(y+8)/126
    # Three layers of waves refracting the band of sunlight
    n=mapnoise()
    def field(u,v):return cv2.remap(n,u.astype('float32'),v.astype('float32'),cv2.INTER_LINEAR,borderMode=cv2.BORDER_WRAP)
    u=x+dx*1.68
    v=71*np.log(z)
    f1=field((u-240)*1.7/(z+.44)+t*16,v*1.4-t*12)
    f2=field((u+141)/(z+.58)-17*t,v+.012*x-t*10)
    f3=field((u-75)/(z+.4)+7*t,v*.36-t*7)
    f=f1*.47+f2*.55+f3*.35
    k1=1.0-np.clip((y/180)**.64,0,1)
    palette=np.array([[17,24,61],[27,33,81],[44,45,102],[69,55,116],[104,66,127],[164,74,128],[221,94,126],[252,126,112],[255,160,101],[255,194,109],[255,222,131],[255,253,174],[255,255,222]],np.float32)
    if blue:
        palette=palette*(1-blue)+np.array([[6,12,38],[11,16,56],[23,28,78],[38,39,94],[52,50,116],[59,67,149],[69,89,164],[86,138,180],[116,179,186],[131,208,188],[138,255,237],[255,253,174],[255,255,222]],np.float32)*blue
    base=1.08+4.45*k1+f*.93+np.maximum(0,f-1.03)*1.96
    shine=np.clip(1.12-np.abs((x-cx+f3*11*z)/(60+z*40+f2*10)),0,1)
    ref=shine**1.45*(4.5+3*k1)+f*.88+np.maximum(0,f2-.5)*1.1
    v=base+ref*.25+np.maximum(ref*.75,0)*np.clip((f1+.37)*1.8,0,1)
    v+=np.maximum(0,1-y/8)*1.3
    if shadow:
        k=shadow
        sh=np.exp(-((x-(W+89-375*k))/180)**2-((y-133+93*k-2*f1-5*f3)/36)**2)*min(1,k*3)
        v-=sh*4.15
    a=palette[np.clip(v,0,12).astype(np.uint8)]
    a+=np.clip(1-y/60,0,1)[...,None]*np.array([20,5,3])
    if shadow:a+=sh[...,None]*np.array([0,55,72])*np.clip((f3[...,None]+.3)*1.5,0,1)
    im.paste(arrim(a),(0,hz))
    d=ImageDraw.Draw(im);r=random.Random(832)
    for j in range(204):
        p=(r.random()+t*.085)%1
        yy=round(hz+1+p*p*180)
        xx=round(cx+r.gauss(0,32+p*37)+5*sin(t*3+j))
        k=sin(t*r.uniform(3.5,9)+j*67)
        sw=r.randrange(2,9);mag=r.uniform(1,6)
        if k<.06 or yy>=H:continue
        box(d,xx,yy,max(1,round(sw*k)),1,'ffdd89')
        if k>.45:
            size=round((k-.4)*p*mag)
            star(d,xx,yy,size,'ffffcb')
    light(im,cx,hz+7,103,68,'fc8035',.29)
def bird(d,x,y,s,t,c):
    a=sin(t*4.2)*.85
    def pp(points):return [(x+i*s,y+j*s) for i,j in points]
    poly(d,pp([(-6,1),(-4,-1),(-1,-1),(7,0),(3,2),(-3,1)]),c)
    for q in (-1,1):
        poly(d,pp([(-2,0),(q*5,-4+a*6),(q*13,-6+a*10),(q*6,-1+a*6),(1,1)]),c)
def birds(im,t,hz,dx):
    d=ImageDraw.Draw(im)
    for j,(x,y,s) in enumerate([(216,-68,.6),(227,-81,.4),(246,-70,.32),(201,-79,.4),(243,-56,.4),(186,-71,.32)]):
        bird(d,x+(11-t)*(34+j)-dx,y+hz+3*sin(j+t*2),s,t+j,'6a3565')
    for j in [0,1,2]:
        x=490-(t-11.6-j*.36)*(264+j*23)
        y=hz-17-j*12-.19*(450-x)+sin(t*5+j)*4
        s=1.5+(410-x)/190
        bird(d,x,y,s,t*1.58+j,'2f204a')
def seashot(t,hz=157,dx=0,shadow=0):
    im,cx=paints(t,hz,dx)
    ocean(im,t,hz,cx,dx,.22*ease(t,13.56,14.),shadow)
    birds(im,t,hz,dx)
    return im
if __name__=='__main__':
    for i,(hz,dx,t) in enumerate([(155,0,11),(212,-38,16),(365,-48,18),(606,-18,20)]):
        save_test(finish(seashot(t,hz,dx)),'sky'+str(i))

