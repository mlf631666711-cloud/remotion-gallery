"""Machined part library & assembly for PRISM-01. mm / right handed, positive Z = face."""
from math import sin,cos,pi,sqrt,radians as rad
import numpy as np
from PIL import Image,ImageDraw,ImageFont
from pathlib import Path
from sequence import DIAL,rot
root=Path(__file__).resolve().parent.parent
rng=np.random.default_rng(524)
# Material (albedo, roughness, metalness, finish)
mats={}
def mat(name,hex,r=.35,m=.8,fx=0):
    mats[name]=([int(hex[i:i+2],16)/255 for i in (0,2,4)]+[r,m,fx])
mat('black','101116',.37,.27);mat('blk','0a0b0d',.26,.35);mat('board','212328',.49,.37)
mat('gr','3c4045',.39,.73);mat('co','996045',.265,.96);mat('warm','bf9e74',.245,.91)
mat('ti','989999',.29,.94);mat('alu','c2c4c6',.25,.96);mat('bright','e4e4e6',.14,.99)
mat('steel','737578',.22,.97);mat('zinc','888982',.3,.92);mat('rim','45464a',.22,.95)
mat('rubber','131417',.57,.09);mat('white','e5e5e3',.38,.18)
mat('ceramic','c7c7c3',.36,.48);mat('ink','b4b6b7',.42,.28,1);mat('blackink','101011',.53,.25,1)
mat('engrave','191a1c',.42,.27,1);mat('etch','eeeeee',.38,.45,1)
mat('dial','696b6d',.28,.94,2);mat('spin','acadad',.24,.97,2)
mat('led','f2f4ff',.23,.17,3);mat('pilot','ff1520',.24,.32,4)
mat('red','e90d14',.235,.44,5);mat('dot','ddedef',.35,.34,6)
mat('pcb','343539',.43,.52,7);mat('gate','030303',1,0,8);mat('dark','050608',.48,.15)
mat('glass','cccccc',.11,.51,9);mat('glass2','cccccc',.14,.51,10)
mat('gloss','08090a',.185,.48);mat('sensor','e2020c',.27,.24,11)
mat('trace','6d6e6d',.36,.82);mat('bar','fc2222',.27,.35,12)
M=np.array(list(mats.values()),'f4')
I={k:i for i,k in enumerate(mats)}
parts=[]; atlas=Image.new('L',(4096,4096))
X=4;Y=4;row=0
def decal(img):
    global X,Y,row
    w,h=img.size
    if X+w+8>4096:X,Y,row=4,Y+row+8,0
    if Y+h>4096:raise ValueError('atlas overflow')
    atlas.paste(img,(X,Y))
    uv=np.array([[X,Y+h],[X+w,Y+h],[X+w,Y],[X,Y]])/4096
    row=max(row,h); X+=w+8
    return uv
def geo(v,n,idx,m,t=None,uv=None):
    v=np.asarray(v,'f4').reshape(-1,3);n=np.asarray(n,'f4').reshape(-1,3)
    if t is not None:
        r,p=t; v=v@r.T+p; n=n@r.T
    ind=np.array(idx,'i4').reshape(-1,3)
    s=np.sum(np.cross(v[ind[:,1]]-v[ind[:,0]],v[ind[:,2]]-v[ind[:,0]])*n[ind[:,0]],axis=1)<0
    ind[s]=ind[s][:,::-1]
    a=np.zeros((len(v),10),'f4')
    a[:,:3]=v;a[:,3:6]=n;a[:,6]=I[m];a[:,7]=group
    if uv is not None:a[:,8:]=uv
    parts.append((group,section,m,a,ind))
def xform(p,x=0,y=0,z=0,t=None):
    R=rot(x,y,z)
    if t is None:return R,np.array(p)
    return t[0]@R,t[0]@p+t[1]
def grid(p,n,m,t=None,wrap=True):
    h,w=p.shape[:2]
    ix=np.arange(w*(h-1))
    if not wrap:ix=ix[ix%w!=w-1]
    j=np.where(ix%w==w-1,ix+1-w,ix+1)
    ix=np.stack((ix,j,ix+w,j,ix+w,j+w),axis=1)
    geo(p,n,ix,m,t)
def tag(p,w,h,img,m='ink',t=None,z=0):
    f=decal(img)
    T=xform(p,z=z,t=t)
    geo([[-w/2,-h/2,0],[w/2,-h/2,0],[w/2,h/2,0],[-w/2,h/2,0]],[[0,0,1]]*4,[0,1,2,0,2,3],m,T,f)
def label(p,h,txt,m='ink',font='bahnschrift.ttf',t=None,z=0,sp=0,w=None):
    f=ImageFont.truetype('C:/Windows/Fonts/'+font,115 if h>=1 else 68)
    im=Image.new('L',(2200,180));d=ImageDraw.Draw(im)
    if sp==0:d.text((3,3),txt,font=f,anchor='lt',fill=255)
    else:
        k=2
        for a in txt:
            d.text((k,3),a,font=f,fill=255,anchor='la');k+=f.getlength(a)+sp
    im=im.crop(im.getbbox())
    if im.width>1536:im=im.resize((1536,int(im.height*1536/im.width)),Image.Resampling.LANCZOS)
    tag(p,w or h*im.width/im.height,h,im,m,t,z)
def logo(s=400):
    im=Image.new('L',(s,round(s*.868)))
    d=ImageDraw.Draw(im)
    for a in [[(0,.866),(.50,0),(.575,.13),(.222,.742),(.59,.742),(.66,.866)],
              [(.314,.685),(.452,.685),(.617,.396),(.887,.866),(1,.866),(.615,.20)]]:
        d.polygon([(round(x*s),round(y*s)) for x,y in a],255)
    return im
# A rounded-rectangle sweep with true secondary edge fillets, and flat walls
def rect(w,h,r,k):
    th=np.concatenate([np.linspace(i*pi/2,(i+1)*pi/2,k) for i in range(4)])
    n=np.array([np.cos(th),np.sin(th)]).T
    c=np.repeat(np.array([[1,1],[-1,1],[-1,-1],[1,-1]])*[w/2-r,h/2-r],k,axis=0)
    return c+r*n,n
def sweep(p,xy,nn,profile,m,t=None,wrap=True):
    prof=np.array(profile)
    s=np.zeros((len(prof),len(xy),3));n=np.zeros_like(s)
    s[:,:,:2]=xy[None,:,:]+prof[:,0,None,None]*nn[None,:,:]
    s[:,:,2]=prof[:,1,None]
    n[:,:,:2]=prof[:,2,None,None]*nn[None,:,:]
    n[:,:,2]=prof[:,3,None]
    grid(s+p,n,m,t,wrap)
def outline(h,b,wall=None,steps=5,top=True,base=True):
    k=[]
    if base:k+=[(-b,-h/2,0,-1)]
    for a in np.linspace(-pi/2,0,steps):
        k+=[(-b+b*cos(a),-h/2+b+b*sin(a),cos(a),sin(a))]
    for a in np.linspace(0,pi/2,steps):
        k+=[(-b+b*cos(a),h/2-b+b*sin(a),cos(a),sin(a))]
    if wall is not None:
        for a in np.linspace(pi/2,pi,steps):k+=[(-wall+b+b*cos(a),h/2-b+b*sin(a),cos(a),sin(a))]
        for a in np.linspace(pi,1.5*pi,steps):k+=[(-wall+b+b*cos(a),-h/2+b+b*sin(a),cos(a),sin(a))]
        k.append(k[0])
    return k
def cap(p,xy,m,t,h,sign=1):
    N=len(xy);i=np.arange(N)
    v=np.zeros((N+1,3));v[:N,:2]=xy;v[:,2]=sign*h/2
    geo(v+p,[[0,0,sign]]*(N+1),np.stack((i,(i+1)%N,i*0+N),axis=1),m,t)
def box(p,w,h,d,r,b,m,t=None,wall=None,k=None):
    b=max(.0002,min(d*.48,b,r*.97));r=min(r,w/2,h/2)
    if wall is not None:b=min(b,wall*.47)
    k=k or (21 if r>3 else 7 if r>.35 else 4 if r>.1 else 2)
    xy,nn=rect(w,h,r,k)
    sweep(p,xy,nn,outline(d,b,wall,7 if b>.3 else 4 if b>.06 else 2),m,t)
    if wall is None:
        for i in (-1,1):cap(p,xy-b*nn,m,t,d,i)
def ring(p,r,d,m,wall=None,b=.06,t=None,N=None,arc=None):
    b=max(.0001,min(b,d*.48,r*.36,(wall or r)*.48))
    N=N or (200 if r>=4 else 88 if r>=1.2 else 40 if r>.46 else 18)
    a=np.linspace(0,2*pi,N,endpoint=False) if not arc else np.linspace(rad(arc[0]),rad(arc[1]),N)
    n=np.array([np.cos(a),np.sin(a)]).T
    sweep(p,r*n,n,outline(d,b,wall,7 if b>.24 else 4 if b>.035 else 2),m,t,arc is None)
    if wall is None:
        for i in (1,-1):cap(p,(r-b)*n,m,t,d,i)
def path(pts,r,m,t=None,K=10):
    p=np.array(pts);v=np.gradient(p,axis=0); v/=np.linalg.norm(v,axis=1,keepdims=True)
    v1=np.cross(v,[0,0,1] if abs(v[0,2])<.95 else [1,0,0])
    v1/=np.maximum(.00001,np.linalg.norm(v1,axis=1,keepdims=True))
    v2=np.cross(v,v1)
    a=np.arange(K)*2*pi/K;n=v1[:,None,:]*np.cos(a)[None,:,None]+v2[:,None,:]*np.sin(a)[None,:,None]
    grid(p[:,None,:]+r*n,n,m,t)
def cable(pts,r,m,t=None):
    from scipy.interpolate import CubicSpline
    s=CubicSpline(np.arange(len(pts)),pts);path(s(np.linspace(0,len(pts)-1,len(pts)*9)),r,m,t,16)
def bolt(p,r,t=None,metal='alu',theta=0,long=False):
    T=xform(p,z=theta,t=t)
    ring((0,0,-.21*r),r,.36*r,metal,b=.107*r,t=T,N=48)
    ring((0,0,-.04*r),r*.84,.048*r,'steel',wall=.044*r,b=.01,t=T,N=48)
    a=np.arange(60)*2*pi/60
    n=np.array([np.cos(a),np.sin(a)]).T
    xy=n*((.43+.082*np.cos(6*a))*r)[:,None]
    sweep((0,0,0),xy,n,[(r*.072,-.028*r,-.75,.68),(0,.012*r,-.48,.87)],'rim',T)
    cap((0,0,.014*r),xy,'dark',T,0)
    if long:
        ring((0,0,-2.04*r),r*.482,3.44*r,'steel',b=.08,t=T,N=24)
        for i in range(12):
            ring((0,0,(-.85-i*.25)*r),r*.532,.142*r,'ti',b=.063*r,t=T,N=24)
def component(x,y,z,w,h,d,m='black',t=None):
    box((x,y,z+d*.5),w,h,d,.063,.042,m,t,k=2)
    for s in (1,-1):box((x+s*w*.412,y,z+d*.5),w*.195,h+.02,d+.032,.045,.03,'zinc',t,k=2)
def section_begin(i,name):
    global group,section
    group=i; section=name
def case():
    section_begin(1,'01   Crystal back')
    box((0,0,-5.94),49.9,75.9,1.84,7.75,.78,'glass2')
    box((0,0,-5.17),48.9,74.9,.58,7.35,.22,'bright',wall=.91)
    box((0,0,-5.12),46.6,72.6,.67,6.37,.27,'rim')
    panel=xform((0,0,-5.48),y=180)
    tag((0,4,0),12,10.42,logo(),'ink',panel)
    label((0,-16,0),1.,'PRISM   /   01','ink',t=panel,sp=12)
    for i in [-1,1]:
        for j in [-1,1]:bolt((19*i,32*j,.08),1.32,panel)
    section_begin(2,'02   Power cell')
    box((0,-1,-3.29),41.5,60,2.91,4,.8,'ti')
    box((0,-1,-3.24),40.8,54,3.1,3.3,.8,'board')
    box((0,-2,-1.72),39.,49,.56,2.5,.18,'gr')
    for j in range(27):
        box((-17+1.28*j,-2.,-1.38),.26,44,.15,.12,.052,'rim')
    for s in (-1,1):
        box((s*20.8,-1,-3.43),1.8,52,3,.66,.31,'rim')
        for j in range(6):
            box((s*20.83,16.-j*.78,-1.85),1.21,.41,.16,.11,.055,'warm')
    section_begin(3,'03   Machined frame')
    box((0,0,.16),49.9,75.9,9.85,7.8,.58,'glass2',wall=1.67)
    box((0,0,.05),46.58,72.58,9.38,6.2,.68,'gr',wall=1.4)
    box((0,0,-4.54),49.5,75.5,.69,7.6,.255,'steel',wall=1.7)
    box((0,0,-4.77),48.5,74.5,.26,7.2,.106,'blk',wall=1.3)
    box((0,0,-1.37),46.7,72.7,.79,6.17,.275,'rim')
    for s in [-1,1]:
        # fine bright perimeter seam, reliefs and mechanical joints
        T=xform((s*23.29,0,0),y=90*s)
        box((0,0,.04),7.45,56,.35,1.5,.16,'steel',T)
        box((0,0,.23),6.34,54,.23,1.1,.092,'board',T)
        for y in (-25,25):bolt((0,y,.46),1.3,T,'ti',y)
        for j in range(32):
            box((0,-22.+j*.48,.38),4.63,.23,.13,.086,.038,'rim',T)
        if s>0:
            for y,h,m in [(16.5,9.5,'red'),(1,14.,'rim')]:
                box((0,y,1.35),5.5,h+1.55,1.51,2.7,.34,'blk',T)
                box((0,y,1.57),5.01,h+1.08,1.16,2.49,.29,'steel',T,wall=.28)
                box((0,y,2.07),4.22,h,2.,2.1,.44,m,T)
                if m=='red':
                    for j in range(9):box((0,y-2.5+.62*j,3.08),2.64,.21,.105,.095,.047,'red',T)
                else:
                    label((0,5.2,3.076),1.66,'+','ink',t=T,z=90)
                    label((0,-3.,3.076),.28,'–','ink',t=T,z=90)
        else:
            label((0,8,.46),2.1,'PRISM–01','ink',t=T,z=-90,sp=9)
    plug=xform((0,-37.95,0),x=90)
    box((0,0,0),12,6,2.6,2.75,.31,'rim',plug)
    box((0,0,1.33),9.55,3.73,.3,1.87,.11,'alu',plug,wall=.37)
    box((0,0,1.35),8.85,3.05,.09,1.5,.04,'dark',plug)
    box((0,0,1.5),6.81,.83,.28,.386,.08,'board',plug)
    for j in [-1,1]:bolt((15*j,0,.41),1.33,plug,'alu',17)
def ports():
    section_begin(0,'04   Headphone outputs')
    for s,x in enumerate([-12,1.3]):
        T=xform((x,0,0),x=-90)
        box((0,0,30.8),10,9.37,12.5,1.4,.38,'black',T)
        ring((0,0,37.22),5.06,2.05,'rim',wall=2.5,t=T,b=.37)
        ring((0,0,38.13),4.64,.88,'steel',wall=2.3,t=T,b=.18)
        ring((0,0,38.56),4.39,.57,'blk',wall=1.68,t=T,b=.11)
        ring((0,0,38.95),4.02,.62,'alu' if s==1 else 'warm',wall=1.60 if not s else 2.1,t=T,b=.188)
        ring((0,0,39.247),3.64,.04,'rim',wall=.083,b=.012,t=T)
        ring((0,0,39.249),3.42,.05,'bright',wall=.072,b=.02,t=T)
        rr=1.78 if s==1 else 2.23
        ring((0,0,38.3),rr+.34,1.65,'rim',wall=.34,b=.058,t=T)
        ring((0,0,37.29),rr+.045,.56,'co',wall=.156,b=.048,t=T)
        ring((0,0,37.02),rr,.05,'dark',t=T)
        if s==0:ring((0,0,39.06),rr+.016,.01,'gate',t=T)
        for j in range(3):
            b=j*120+16
            T1=xform((0,0,0),z=b,t=T)
            box((0,3.85,39.251),.48,.38,.04,.06,.016,'gr',T1)
    T=xform((14.5,0,0),x=-90)
    box((0,0,37),9.45,5.35,3.3,2.675,.33,'rim',T)
    box((0,0,38.52),8.25,4.28,.51,2.14,.17,'black',T)
    box((1.5,0,38.93),4.3,3.55,1.23,1.76,.34,'red',T)
    for j in [-1,0,1]:box((1.5+j*.62,0,39.551),.27,1.87,.13,.125,.063,'red',T)
    ring((-2.48,0,38.82),.57,.09,'pilot',t=T)

    # laser-etched mono legends normal to the socket plane
    face=xform((0,38.04,0),x=-90)
    for x,serial in ((-12,'4.4'),(1.3,'3.5')):
        label((x+5.69,0,.03),.81,serial,'etch','bahnschrift.ttf',face,90,sp=4)
        for j in [-1,1]:
            box((x+5.69,j*2.37,.02),.122,1.29,.08,.055,.029,'ti',face)
        for j in range(7):
            b=xform((x,0,39.27),z=j*6.-18,t=face)
            box((0,2.91,0),.079,.38 if j%3==0 else .24,.026,.037,.012,'rim',b)
        for j in [-1,1]:
            tt=xform((x+1.4*j,30.5,4.74))
            for k in range(3):
                box((0,2.76+.66*k,.051),1.85,.261,.15,.109,.04,'steel',tt)
        label((x,30.32,4.73),.94,('BAL' if x<0 else 'OUT'),'ink','consola.ttf',sp=8)
        for j in [-1,1]:
            box((x+j*3.66,30.5,4.68),.17,6.91,.22,.057,.036,'rim')
    for j in (-1,1):
        ring((-18.79,j*2.52,.09),.53,.17,'gr',t=face)
        ring((-18.79,j*2.52,.21),.38,.102,'dark',t=face)
def board():
    section_begin(0,'05   Logic board')
    box((0,0,1.34),44.54,70.,1.19,5,.39,'pcb')
    box((0,0,1.21),44.59,70.06,.13,5,.04,'zinc',wall=.19)
    box((0,0,.58),42,68,.54,5,.21,'board')
    for s in [-1,1]:
        for j in [-1,1]:
            x,y=19.6*s,32.7*j
            ring((x,y,2.81),1.83,4.45,'steel',.47,.15)
            ring((x,y,4.96),1.58,.35,'warm',.35,.12)
    # top deck RF can
    box((12.9,30.85,3.01),9.94,5.58,1.91,.95,.27,'gr')
    box((12.9,30.85,4.09),10.26,5.91,.52,.81,.19,'rim')
    label((13.45,31.81,4.394),1.41,'BT','ink','bahnschrift.ttf',sp=12)
    for j in range(7):
        box((15.97-.82*j,29.74,4.385),.36,1.27,.11,.126,.045,'steel')
    ring((16.41,31.81,4.387),.53,.115,'red',b=.046)
    # signal path: fine angled copper tracks with through-hole vias, passive arrays
    for x,y,n,l,theta in [(-14,-8.34,9,13,0),(4,-25.,7,12,0),(-17.,24.,12,22,86),(16,-8,8,14,0),(-4,6,10,22,12),(7,9,9,19,180)]:
        T=xform((x,y,1.95),z=theta)
        for j in range(n):
            v=-.32*j
            path([(-l/2,v,0),(-l/8+.08*j,v,0),(2+.08*j,v+2+l/8,0),(l/2,v+2+l/8,0)],.055,'trace',T,6)
            ring((-l/2,v,.01),.137,.04,'warm',.065,.015,T,12)
    for s in [-1,1]:
        for x,y,n in [(20.64,21,12),(16.4,30,7),(16.1,-7,7),(20.54,-9,17),(18.86,-19,5),(17.32,-24.3,7),(8.65,-26.,6)]:
            for j in range(n):
                component(x*s,y-1.045*j,1.94,rng.uniform(1.2,1.68),.68,rng.uniform(.38,.76),rng.choice(['blk','black','gr','ti','board','zinc']))
        for j in range(22):
            x,y=s*rng.uniform(8,21.84),rng.uniform(-31,29)
            ring((x,y,1.968),.235,.056,'warm' if j%4==0 else 'ti',.092,.02,N=14)
        for j in range(4):
            x,y=s*(18.58-j*1.25),-3.81
            ring((x,y,2.09),.45,.25,'warm',N=24)
        for y in (-24,18.):
            box((s*20.65,y,2.37),2.62,3.17,.87,.25,.1,'gr')
            bolt((s*20.65,y,2.91),1.05,None,'ti',y)
    for x,y,l in [(-11.2,-26.05,6.63),(12.95,-25.2,5.41),(3.5,30.17,3.92),(-14.23,-5.7,2.9)]:
        T=xform((x,y,2.06))
        box((0,0,.48),l,l,.96,.24,.13,'blk',T)
        for a in range(4):
            A=xform((0,0,0),z=90*a,t=T)
            for j in np.arange(-.41*l,.44*l,.53):
                box((j,l/2+.4,.16),.28,1.06,.27,.08,.049,'ti',A,k=2)
        ring((-l*.32,l*.32,1.),.18,.08,'steel',N=16,t=T)
        tag((0,.55,1.001),l*.29,l*.252,logo(180),'ink',T)
        if l>5:label((0,-1.22,1.003),.61,'PR / D01','ink','consola.ttf',T)
    # tinted red insulated lead with a silver clamp
    for s in [0,1]:
        cable([(18.12,-29.25,2.56),(17.9,-27,3.51),(19.3,-25.1,4.04),(20.3,-20,4.14),(20.31,-12,4.10),(19.64,-9.21,4.05),(16.1,-5.9,3.84),(15.7,-4.87,2.73)],.478,'red' if s==1 else 'blk',xform((s*1.03,0,0)))
    for x,y in [(18.7,-28.7),(16.55,-5.53)]:
        box((x,y,3.22),3.08,2.87,2.49,.47,.25,'blk')
        for k in [-1,1]:
            box((x+k*.69,y,4.47),.68,1.96,.36,.156,.065,'zinc')
        for k in [-1,1]:
            ring((x+k*.68,y-.44,4.66),.227,.101,'black',N=20)
    for j in (-19,-14.2):
        box((20.82,j,4.51),2.56,1.24,.61,.33,.25,'ti')
    # separate silver legend along the lower spine
    box((0,-32.22,2.96),33.09,5.16,1.9,1.52,.32,'rim')
    box((0,-32.24,3.93),32.73,4.84,.4,1.36,.16,'ti')
    label((-6.04,-32.24,4.149),2.12,'PRISM-01','blackink',sp=12)
    for j in range(30):
        h=rng.choice([1.3,1.67,2.08])
        box((4.85+j*.31,-31.22-h*.5,4.141),rng.choice([.08,.132,.205]),h,.032,.021,.006,'blk',k=2)
    # Contrasting bridge and two toothed terminal strips
    box((0,-25.1,2.81),12.67,6.53,1.67,.94,.28,'steel')
    box((0,-25.1,3.67),11.53,5.41,.53,.64,.17,'rim')
    for i in range(16):
        box((-4.95+.66*i,-25.1,3.94),.32,4.6,.41,.143,.097,'zinc')
    for x in (-10.,0.,10.):
        box((x,-8.55,2.71),9.5,2.35,1.21,.45,.19,'rim')
        for i in range(10):
            box((x-4.05+.9*i,-8.5,3.27),.47,1.77,.4,.16,.11,'ti' if i%4 else 'warm')
    for y in [-34.,-30.,-7.,-11.]:
        box((-20.6,y,2.34),2.16,.39,.36,.13,.06,'warm')
    for s in [-1,1]:
        for i in range(8):
            ring((s*(4.8+i*.83),33.75,2.21),.21,.3,'warm',b=.07)
def display():
    section_begin(0,'06   OLED and spectrum')
    box((-.9,-15.75,3.17),36.83,11.27,2.09,2.22,.32,'rim')
    box((-.9,-15.75,4.12),36.67,11.01,.67,2.12,.25,'steel',wall=.26)
    box((-.9,-15.75,4.16),35.99,10.4,.47,1.76,.18,'gloss')
    box((-.85,-15.78,4.392),35.47,9.88,.17,1.56,.05,'blk')
    # BT rune
    im=Image.new('L',(180,300));d=ImageDraw.Draw(im)
    d.line([(10,80),(155,221),(82,281),(82,19),(155,79),(10,222)],fill=255,width=18,joint='curve')
    tag((-15.72,-15.65,4.501),2.13,3.74,im,'etch')
    ring((-15.72,-18.91,4.52),.358,.088,'pilot',N=28)
    for j in range(38):
        for k in range(11):
            z=4.502
            # screen pixels are apertures; the illumination comes from the audio envelope
            x=-12.21+.735*j
            y=-15.75+.73*(k-5)
            a=np.linspace(0,2*pi,16,endpoint=False)
            v=np.stack((x+.251*np.cos(a),y+.251*np.sin(a),a*0+z),axis=1)
            o=np.arange(1,len(a)-1)
            geo(v,[[0,0,1]]*len(a),np.stack((o*0,o,o+1),axis=1),'dot',uv=np.array([[j,k]]*len(a)))
def cover():
    section_begin(4,'07   Sapphire front')
    # transparent plate surrounding an open round bore for the encoder
    w,h,r=50,76,7.8
    xy,nn=rect(w,h,r,28);b=.793;d=1.89;z=6.097
    # subdivide walls so circular inner lip remains round
    A=[];B=[]
    for i in range(len(xy)):
        n=max(1,round(np.linalg.norm(xy[(i+1)%len(xy)]-xy[i])/.38))
        for j in range(n):
            A.append(xy[i]+(xy[(i+1)%len(xy)]-xy[i])*j/n)
            B.append(nn[i])
    xy,nn=np.array(A),np.array(B)
    sweep((0,0,z),xy,nn,outline(d,b,None,9),'glass')
    cc=np.array([0,DIAL])
    uv=xy-cc;uv=uv/np.linalg.norm(uv,axis=1,keepdims=True)
    sweep((0,DIAL,z),uv*19.57,uv,[(.27,d/2,0,1),(.06,d/2-.125,-.71,.71),(0,d/2-.37,-1,0),(0,-d/2+.14,-1,0),(.09,-d/2,-.12,-.99)],'glass')
    for k in [-1,1]:
        p=np.zeros((2,len(xy),3))
        p[0,:,:2]=xy-b*nn;p[1,:,:2]=cc+(19.84 if k==1 else 19.66)*uv;p[:,:,2]=z+k*d/2
        n=np.zeros_like(p);n[:,:,2]=k
        grid(p,n,'glass')
    box((0,0,5.16),49.59,75.59,.37,7.643,.131,'bright',wall=.54)
    box((0,0,5.04),48.6,74.6,.46,7.16,.203,'blk',wall=1.03)
    box((0,0,5.37),46.3,72.3,.37,6.03,.11,'ti',wall=.38)
    for s in [-1,1]:
        T=xform((s*22.82,0,5.43))
        for y in [15.,-3.,-22.]:
            box((0,y,0),1.05,11.5,.54,.4,.14,'rim',T)
            box((0,y,.26),.22,10.,.2,.11,.05,'alu',T)
    section_begin(7,'08   Torx captive screws')
    for s in (-1,1):
        for j in (-1,1):
            x,y=19.6*s,32.7*j
            ring((x,y,6.98),1.97,.47,'rim',.46,.15)
            ring((x,y,7.14),1.79,.26,'alu',.27,.1)
            bolt((x,y,7.336),1.435,metal='steel',theta=s*26+j*45,long=True)
def encoder():
    section_begin(0,'09   Magnetic encoder')
    T=xform((0,DIAL,0))
    for r,z,d,m,bore in [(18.94,2.54,1.49,'rim',6),(18.56,3.28,.62,'steel',15.38),(17.69,3.64,.22,'bright',17.35),(16.96,3.67,.24,'black',15.88),(15.7,3.64,.35,'gr',13.57),(14.42,3.96,.48,'bright',13.74),(13.8,3.71,.64,'blk',5.23),(6.61,4.08,.97,'steel',4.84),(5.28,4.45,.83,'alu',3.37),(4.22,4.81,.57,'rim',1.38),(2.4,5.29,.65,'ti',.98),(1.39,5.63,.46,'blk',.84)]:
        ring((0,0,z),r,d,m,r-bore,min(.13,d*.3),T)
    ring((0,0,5.73),.82,.323,'sensor',b=.159,t=T)
    for j in range(12):
        r=6.82+j*.572
        ring((0,0,4.13),r,.553,'co',wall=.543,b=.269,t=T)
    for j in range(3):
        A=xform((0,0,0),z=120*j+13,t=T)
        box((0,10.01,4.54),1.42,8.31,.39,.31,.115,'rim',A)
        box((0,10.,4.78),.33,7.85,.13,.15,.04,'ti',A)
        bolt((0,15.5,4.07),1.21,A,'ti',7*j)
    for j in range(30):
        A=xform((0,0,0),z=12*j,t=T)
        box((0,17.04,3.89),.614,1.12,.42,.17,.094,'warm' if j%5 else 'white',A)
    for j in range(6):
        A=xform((0,0,0),z=60*j,t=T)
        box((0,3.24,5.116),.73,.73,.2,.25,.09,'blk',A)
    section_begin(5,'10   Indexed light guide')
    ring((0,0,5.78),19.41,2.66,'rim',3.89,.314,T)
    ring((0,0,6.95),19.25,.62,'bright',.44,.14,T)
    ring((0,0,7.17),18.84,.36,'blk',3.22,.124,T)
    ring((0,0,7.28),16.17,.28,'alu',.245,.072,T)
    ring((0,0,7.34),18.73,.08,'gr',.146,.035,T)
    for a in [(12,119),(128,203),(216,240),(303,348)]:
        ring((0,0,7.393),18.36,.149,'led',.532,.068,T,92,a)
    ring((0,0,7.395),18.36,.16,'pilot',.532,.07,T,42,(-57,-30))
    for j in range(71):
        A=xform((0,0,0),z=145.-j*290/70,t=T)
        box((0,16.98,7.395),.154 if j%5 else .228,.63 if j%5 else 1.13,.132,.069,.033,'white' if j%5 else 'led',A,k=3)
    label((-5.04,-16.39,7.384),.177,'–','ink',t=T)
    label((5.04,-16.39,7.384),1.27,'+','ink',t=T)
    label((0,-17.05,7.384),.91,'VOL','etch',t=T,sp=8)
    section_begin(6,'11   Knurled dial')
    ring((0,0,6.45),11.84,1.45,'black',4.04,.33,T)
    ring((0,0,7.16),15.53,1.18,'steel',None,.244,T)
    ring((0,0,7.79),15.54,.486,'bright',.54,.129,T)
    ring((0,0,9.195),15.32,2.83,'rim',None,.29,T)
    for j in range(150):
        a=j*2*pi/150
        A=xform((0,0,0),z=j*2.4,t=T)
        box((0,15.293,9.08),.393,.473,2.32,.147,.109,'ti',A,k=4)
    ring((0,0,10.318),15.52,.517,'bright',.86,.145,T)
    ring((0,0,10.528),15.23,.399,'steel',.54,.145,T)
    ring((0,0,10.542),14.914,.392,'dial',5.13,.179,T)
    ring((0,0,10.636),9.908,.228,'alu',.186,.086,T)
    ring((0,0,10.539),9.821,.334,'blk',None,.152,T)
    ring((0,0,10.682),9.44,.193,'spin',None,.088,T)
    # radial grooves at the brushed bevel

    box((0,12.487,10.743),1.39,4.16,.104,.666,.043,'blk',T)
    box((0,12.487,10.807),1.02,3.77,.149,.48,.066,'pilot',T)
    section_begin(8,'12   Centre medallion')
    tag((0,DIAL,10.823),5.1,4.435,logo(512),'blackink')
def write():
    case();ports();board();display();cover();encoder()
    batches=[]
    print('Meshes:',len(parts),'Atlas:',Y+row)
    atlas.save(root/'work'/'decals.png')
    import pickle
    with open(root/'work'/'model.pkl','wb') as f:pickle.dump((parts,mats),f,protocol=4)
    for batch in (0,1,2):
        vv=[];ii=[];k=0
        for group,name,m,a,ind in parts:
            if {'glass':2,'glass2':1}.get(m,0)!=batch:continue
            vv.append(a);ii.append(ind+k)
            k+=len(a)
        a=np.vstack(vv);inds=np.vstack(ii).astype('u4')
        print(batch,len(a),'vertices,',len(inds),'triangles')
        batches.extend([a,inds])
    np.savez(root/'work'/'scene.npz',M,*batches)
if __name__=='__main__':write()

