collect('05    Breakfast    /    French roast')
def bean(pos,rz=0,s=1,par=None,lively=False):
    b=root('Arabica',pos,par,(0,0,rz))
    m=choose(beanm);vs=[];fs=[]
    n=32;k=44
    for i in range(n+1):
        u=(i+.03)/(n+.06);x=.206*cos(u*pi);z0=sin(u*pi)**.85
        for j in range(k):
            a=T*j/k
            y=.14*z0*cos(a);z=.112*z0*sin(a)
            if z>0:
                z=z*.89-.044*exp(-(y/.023)**2)*z0
            y+=.018*sin(x*19)*z0
            vs.append((x,y,z))
            if i:
                h=(i-1)*k+j;l=(i-1)*k+(j+1)%k
                fs.append((h,h+k,l+k,l))
    mesh('French roast',vs,fs,m,par=b)
    pts=[]
    for i in range(23):
        a=(i+1)*pi/24;x=.206*cos(a);q=sin(a)**.85
        pts.append((x,.018*sin(x*19)*q,.055*q))
    path('Roast cleft',pts,.014,shadow,b,weights=[.2+.8*sin(i*pi/22) for i in range(23)])
    b.scale=(s,s,s)
    return b
for j in range(19):
    a=j*2.4;r=.51*sqrt(j/19)
    o=bean((r*sin(a),Y+r*cos(a),4.214+U(-.016,.031)),U(-1.9,1.9),U(.69,.91),rig)
    o.rotation_euler.x=U(-.58,.58)
for j in range(6):
    a=j*2.4;r=.412*sqrt(j/6)
    bean((r*sin(a),Y+r*cos(a),4.329+U(-.01,.013)),U(-2,2),.8,rig)
fliers=[bean((0,0,0),lively=True)for _ in range(3)]
for j,(x,y,r,s) in enumerate([(-4.28,-1.3,.7,.79),(-3.87,-1.01,-.64,.9),(-4.29,-.834,1.9,.65),(1.84,-2.32,-.65,.85),(2.22,-2.18,.32,.8),(2.3,-1.78,1.32,.69),(1.39,-2.63,.83,.63),(-3.82,-3.16,.19,.68),(-.39,-3.09,-.54,.86),(.05,-3.32,.82,.69),(.32,-2.94,-.31,.73),(2.422,-.76,-.35,.73),(-2.99,.2,-.15,.66)]):
    bean((x,y,.108*s),r,s)
collect('06    Demitasse    /    A marigold')
def flower(name,pos,r,mat,heart,par=None,n=8,rot=None):
    o=root(name,pos,par,rot)
    for j in range(n):
        a=j*T/n+U(-.04,.04)
        ball('Petal',(.61*r*sin(a),.037*r*cos(a*2),.61*r*cos(a)),(r*U(.215,.247),r*.142,r*U(.35,.433)),mat,o,(.16*sin(a),a,0),20,.006*r)
    ball('Pollen',(0,-.09*r,0),(.36*r,.188*r,.36*r),heart,o,N=24,w=.006*r)
    return o
def plate(pos,r,mat,par=None):
    o=root('Butter dish',pos,par)
    lathe('Saucer',(0,0,0),[(.004,.002),(.46,.002),(.51,.018),(.596,.038),(.72,.069),(.937,.144),(.982,.168),(.999,.201),(.987,.215),(.941,.225),(.875,.204),(.71,.147),(.54,.108),(.413,.107),(.332,.102),(.01,.102)],mat,o,N=92,rough=.006)
    tor('Painted rim',(0,0,.217),.925,.017,vanilla,o,w=.004)
    tor('Dimple',(0,0,.111),.515,.012,brass,o)
    o.scale=r,r,r
    return o
CP=(-2.17,-2.36,.119)
saucer=plate((CP[0],CP[1],.004),1.09,terra)
cup=root('Daisy cup',(0,BY,.548))
lathe('Pinched stoneware',(0,0,0),[(.001,.015),(.32,.011),(.371,.012),(.412,.038),(.423,.073),(.428,.105),(.469,.145),(.529,.225),(.568,.316),(.601,.437),(.624,.611),(.632,.786),(.638,.85),(.636,.883),(.623,.906),(.593,.917),(.561,.907),(.55,.889),(.542,.636),(.518,.438),(.486,.347),(.413,.227),(.311,.153),(.163,.141),(.001,.141)],vanilla,cup,N=96,rough=.01)
tor('Terracotta lip',(0,0,.888),.619,.034,terra,cup,N=96,w=.005)
tor('Lower stripe',(0,0,.103),.434,.018,terra,cup,w=.003)
tor('Upper stripe',(0,0,.788),.638,.011,ochre,cup,w=.005)
curve('Cup handle',[(.565,0,.679),(.742,0,.744),(.921,0,.695),(.972,0,.553),(.875,0,.384),(.664,0,.285),(.521,0,.287)],.084,vanilla,cup,[1.06,1.04,1,.98,.95,.89,.85])
da=flower('Daisy',(0,-.609,.473),.237,terra,ochre,cup,8,(.195,0,0))
for p in da.children:
    p.location.y+=.68*p.location.x**2+.17*p.location.z**2
for s in [-1,1]:
    for j in [1,2,3,4]:
        a=j*.727*s
        if s==1 and j==2:continue
        flower('Sprig',(.609*sin(a),-.609*cos(a),.487),.102 if j%2 else .142,ochre if j%2 else terra,terra if j%2 else ochre,cup,7,(.195,0,a))
# Meniscus, crema and individually animated concentric ripples
liquid=root('Crema',(0,0,.828),cup)
cyl('Brew',(0,0,-.075),.544,.145,coffee,.028,liquid)
ball('Crust',(0,0,0),(.55,.55,.033),foam,liquid,N=80,w=.005)
tor('Golden edge',(0,0,.01),.509,.028,froth,liquid,w=.006)
tor('Crema tide',(0,0,.021),.459,.012,caramel,liquid,w=.006)
bubbles=[]
for i in range(45):
    a=U(0,T);r=U(.397,.518);s=U(.008,.028)
    o=ball('Bubbles',(r*sin(a),r*cos(a),.03), (s,s,.66*s),choose([froth,froth,caramel,milk]),liquid,N=14)
    bubbles.append(o)
ripples=[tor('Ripples',(0,0,.034),.4,.014,m,liquid,w=.009) for m in (froth,caramel,froth)]
# Hand-piped latte heart made from a closed, softly domed surface
def make_heart():
    vs=[];fs=[];N=100
    for i in range(17):
        p=(i+.0001)/16
        for j in range(N):
            a=-j*T/N
            h=(13*cos(a)-5*cos(2*a)-2*cos(3*a)-cos(4*a)+2.5)/16
            x=.316*sin(a)**3+.009*sin(a);y=.324*h
            vs.append((p*x,p*y,.007+.028*(1-p**3)**.5 if p<1 else 0))
            if i:
                a=(i-1)*N+j;b=(i-1)*N+(j+1)%N;fs.append((a,a+N,b+N,b))
    o=mesh('Heart of milk',vs,fs,milk,(0,0,.042),liquid)
    md=o.modifiers.new('Round edge','SOLIDIFY');md.thickness=.02
    return o
heart=make_heart()
swirls=[]
for s in (-1,1):
    o=curve('Rosetta',[(s*.135,-.285,.039),(s*.331,-.123,.04),(s*.372,.081,.035),(s*.32,.24,.033),(s*.216,.306,.037)],.024,milk,liquid,[.14,1.1,.77,.62,.09]);swirls.append(o)
# Droplets and stream sculpted around the physical bottom of the group
stream=root('Extraction',(0,BY,1.884))
flow=lathe('Espresso ribbon',(0,0,0),[(.051,-1),(.046,-.93),(.032,-.875),(.031,-.805),(.032,-.7),(.033,-.584),(.035,-.48),(.037,-.36),(.041,-.244),(.043,-.137),(.049,-.065),(.061,-.028),(.067,.004)],coffee,stream,N=36,rough=.009)
curve('Crema streak',[(-.013,-.057,0),(-.021,-.032,-.21),(-.005,-.034,-.51),(.012,-.029,-.775),(-.013,-.034,-.96)],.007,caramel,stream,[1,1.5,1,.6,.53])
droplet=lathe('First drop',(0,BY,1.78),[(.0001,-.091),(.04,-.081),(.072,-.055),(.081,-.013),(.078,.01),(.06,.041),(.045,.077),(.032,.125),(.017,.158),(.001,.168)],coffee,N=48,rough=.002)
# Each wisp is a tapered hand-rolled coil. Animate its control points on twos.
wisps=[]
for i in [-1,0,1]:
    o=path('Ribbon of steam',[(i*.25,0,.862+.07*j)for j in range(16)],.039,steam,cup,weights=[.04+.93*sin(pi*j/15)**.62 for j in range(16)],res=4)
    wisps.append(o)

