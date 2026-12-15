collect('09    Swinging shop sign    /    MOKA-MINI')
sign=root('Shop sign',(-3.88,-1.65,3.398))
# Enamel oval sign with rolled piping, daisy and hand-modelled type
lathe('Shop medallion',(0,0,0),[(.001,-.105),(.88,-.105),(.958,-.088),(.993,-.055),(1,-.006),(.995,.022),(.978,.064),(.945,.096),(.885,.112),(.01,.112)],darkred,sign,face,N=128,rough=.008,sx=2.077,sy=1.013)
lathe('Terracotta face',(0,-.092,0),[(.001,0),(.96,.004),(.979,.036),(.97,.059),(.945,.078),(.88,.085),(.001,.085)],terra,sign,face,N=128,rough=.005,sx=2.041,sy=.974)
tor('Double piping',(0,-.164,0),1.917,.024,yellow,sign,face,N=140,sy=.462,w=.004)
tor('Brass bevel',(0,-.119,0),2.011,.037,gold,sign,face,N=140,sy=.473,w=.005)
lettering('MOKA-MINI',(0,-.207,.0),3.429,darkred,sign,be=.018,th=.04,space=1.08)
lettering('MOKA-MINI',(0,-.257,.027),3.433,vanilla,sign,be=.013,th=.033,space=1.08)
flower('Marigold',(0,-.216,.528),.199,vanilla,ochre,sign)
for s in (-1,1):
    curve('Leaf flourish',[(.292*s,-.202,.505),(.524*s,-.205,.522),(.794*s,-.204,.455),(1.06*s,-.199,.391)],.024,yellow,sign,[.13,1.12,.88,.12])
    curve('Lower flourish',[(.246*s,-.203,-.5),(.494*s,-.204,-.49),(.81*s,-.204,-.433)],.024,yellow,sign,[.16,1,.16])
    cyl('Brass pin',(1.126*s,-.207,.595),.055,.072,gold,.024,sign,face)
    curve('Suspension',[(1.126*s,-.192,.599),(1.179*s,-.09,.858),(1.226*s,.011,1.698),(1.274*s,0,5.644)],.024,cocoa,sign)
b=bean((0,-.221,-.488),.38,.79,sign)
b.rotation_euler=(pi/2,.45,0)
def hop(t):
    t=lo(t);return 4*t*(1-t)
def advance_beans(f):
    for i,b in enumerate(fliers):
        t=f-i*3
        # Three small hops, a wind-up, and a different high arc for each bean
        x=-2.35-i*.689+.885*ramp(t,0,9)+.759*ramp(t,9,18)-.154*ramp(t,22,26)
        y=-2.044-.078*i+.035*sin(t*.2)
        z=.149+.475*hop(t/9)+.282*hop((t-9)/9)+.073*hop((t-18)/5)
        rx=.813+.22*sin(max(0,t)*.55+i);rz=-.36+.43*i-.48*sin(max(0,t)*.35+i);ry=.85*hop(t/9)-.6*hop((t-9)/9)
        start=29+5*i;end=50+5*i
        u=lo((f-start)/(end-start))
        if f>=start:
            x=lerp(x,[-.32,.231,-.078][i],u)-[1.685,1.15,.821][i]*sin(pi*u)**1.3
            y=lerp(y,.13+[-.108,.029,-.238][i],u**2.36)
            z=lerp(.158,4.456,u)+11.205*u*(1-u)+.15*hop((f-end)/4)
            rx=.55+2*pi*u+.43*hop((f-end)/5);ry=.125+(-1)**i*2*pi*u;rz=.37+.28*i+pi*u
        squash=1+sum(-.156*exp(-((t-w)/.74)**2)for w in (0,9,18))-.21*exp(-((f-start+1)/1.6)**2)-.118*exp(-((f-end)/.76)**2)
        size=1.22-.34*ramp(f,end-6,end)
        key(b,f,location=(x,y,z),scale=(size/sqrt(squash),size/sqrt(squash),size*squash),rotation_euler=(rx,ry,rz))
def cup_pos(f):
    s=at(f,(72,-3.892),(80,.149),(83,-.081),(85,0))
    key(saucer,f,location=(CP[0]+s,CP[1]+.166*s,.004),rotation_euler=(0,0,.11*s))
    # Move straight into the recess after clearing the steam wand
    x=CP[0]+s+at(f,(81,0),(84,-.112),(93,-CP[0]+.046),(97,-CP[0]))
    y=CP[1]+.166*s+at(f,(86,0),(91,.423),(100,BY-CP[1]+.034),(102,BY-CP[1]))
    z=at(f,(83,.109),(89,.777),(94,.537),(96,.601),(98,.537))
    ry=at(f,(72,-.037),(80,.14),(82,-.08),(85,-.168),(89,.205),(94,-.04),(98,0))
    rz=at(f,(74,-.48),(81,.16),(85,.08),(91,.351),(97,-.083),(101,.05),(149,.05),(181,-.05))
    if f>183:
        x=at(f,(185,0),(191,-.093),(193,-.357),(200,CP[0]-.041),(203,CP[0]))
        y=at(f,(185,BY),(192,-2.26),(200,CP[1]-.034),(203,CP[1]))
        z=at(f,(191,.537),(193,.658),(195,.71),(200,.106),(201,.158),(203,.107))
        ry=at(f,(189,0),(195,-.041),(200,.017),(202,0))
        rz=at(f,(184,-.05),(191,-.26),(200,.064),(204,0),(233,-.19),(250,.03),(287,.06))
    sq=1-.063*exp(-((f-83)/1.2)**2)-.069*exp(-((f-94)/.9)**2)-.036*exp(-((f-200)/.85)**2)
    key(cup,f,location=(x,y,z),rotation_euler=(ry*.32,ry,rz),scale=(1/sqrt(sq),1/sqrt(sq),sq))
    return V((x,y,z))
def extract(f):
    fill=ramp(f,145,178);level=lerp(.231,.813,fill)
    size=at(f,(142,0),(145,.534),(150,.692),(162,.91),(176,1))
    key(liquid,f,location=(0,0,level+.003*sin(f*1.3)*ramp(f,156,164)),scale=(size,size,1 if f>=143 else 0))
    u=at(f,(131,0),(137,.59),(140,.9),(141,1.08),(143,1.03),(144,.84),(145,0),(175,0),(178,1),(180,.9),(181,0))
    z=at(f,(131,1.883),(140,1.767),(141,1.705),(142,1.607),(143,1.407),(144,1.132),(145,.84),(146,1.886),(178,1.757),(179,1.545),(180,1.404))
    key(droplet,f,location=(0,BY,z),scale=(u,u,u*at(f,(138,1),(141,1.31),(143,.94),(177,1),(180,.74))))
    # coffee thickness varies on consecutive exposures
    width=at(f,(145,0),(147,.73),(152,1.21),(166,1.05),(173,.735),(176,.74),(178,0))*(1+.081*sin(f*2.19))
    long=1.884-(level+.537)+.008
    key(stream,f,scale=(width,width,long*ramp(f,145,149)),rotation_euler=(0,.016*sin(f*1.34),0))
    for j,r in enumerate(ripples):
        p=((f+4*j)%12)/12
        scale(r,f,(.13+.95*p)*ramp(f,146,152)*(1-ramp(f,181-j,190-j)) if p<.96 else 0)
    for j,o in enumerate(bubbles):
        v=(.86+.14*sin(j+f*.7)*(1-ramp(f,178,204)))*ramp(f,150+(j*23)%29,157+(j*23)%29)
        scale(o,f,v)
    p=at(f,(208,0),(211,.151),(216,.534),(222,1.07),(225,.953),(228,1))
    key(heart,f,scale=(p,p,p),rotation_euler=(0,0,-.55*(1-p)))
    for i,o in enumerate(swirls):
        scale(o,f,at(f,(216+i*2,0),(224+i*2,1.041),(229+i*2,1)))
    for i,o in enumerate(wisps):
        # two sizes and different phases make the steam unroll into the air
        g=ramp(f,232+2*i,243+2*i)
        key(o.data,f,bevel_depth=.037*g*(.89+.11*cos(.52*f+i)))
        if g==0:continue
        a=f*.271+i*2.4
        for j,pt in enumerate(o.data.splines[0].points):
            t=j/15
            x=(i-1)*.223+.104*sin(7*t-a+i*.63)*(.61+t*.55)+.068*t
            y=.045*sin(a*1.4+t*4)+.066
            z=.874+g*t*((.983 if i==1 else .742)+.132*sin(a))
            key(pt,f,co=(x,y,z,1))
def sign_pos(f):
    dz=at(f,(241,4.39),(250,-.171),(254,.088),(258,-.032),(262,0))
    ph=(f-250)
    wob=exp(-max(0,ph)/13)*sin(.424*ph)
    key(sign,f,location=(-4.129+.036*wob,-1.765,3.384+dz),rotation_euler=(0,.057*wob,rad(18)))
def directing(f,c):
    if f<24:
        u=sm(f/23)
        shot(f,(-2.76+1.178*u,-2.1,.438-.141*u),3.27+.46*u,-16+10*u,13-4*u,66,(-2.51+u,-2.165,.262),.219)
    elif f<48:
        u=sm((f-24)/23)
        shot(f,(-.223+.103*u,-.31,2.356+.516*u),11.11+.396*u,-5+5*u,7-3*u,70,(0,-.86,2.46),.179)
    elif f<72:
        u=sm((f-48)/23)
        shot(f,(.0,.125,4.521-.118*u),3.966-.411*u,-22.+19*u,32-14*u,76,(0,.117,4.483+.08*ramp(f,61,69)),.406)
    elif f<102:
        u=ramp(f,81,99)
        shot(f,(-2.209+2.296*u,-1.668+.778*u,.653+.59*u),4.916-.759*u,-13+13*u,10.-5*u,62,(c[0],c[1]-.286,c[2]+.5),.273)
    elif f<132:
        p=ramp(f,107,114);q=ramp(f,119,129)
        x=-.876+1.639*p-.675*q
        shot(f,(x,-1.31,2.962+.029*p+.168*q),1.848+.024*p+1.283*q,-18.+34*p-15*q,6.-5*p+3*q,78,(x,-1.47,3.075),.462)
    elif f<150:
        p=ramp(f,135,148)
        shot(f,(0,BY,1.793-.161*p),1.422+.515*p,-17+8*p,-4+6*p,80,(0,BY,1.769-.28*p),.715)
    elif f<186:
        u=sm((f-150)/35)
        shot(f,(.068+.026*u,BY,1.247-.03*u),3.881-.923*u,-29.+34*u,5.8+13*u,78,(0,BY-.422+.343*u,1.1+.21*u),.39)
    elif f<204:
        u=ramp(f,185,203)
        shot(f,(.4*c.x-.158-1.074*u,.44*c.y-1.05,.974-.31*u),5.774-.856*u,16-12*u,11+12*u,63,(c.x,c.y-.29,c.z+.58),.319)
    elif f<234:
        u=sm((f-204)/29)
        shot(f,(-2.089,-2.354,.939),3.16-.527*u,-14.+17*u,82+7.75*u,70,(-2.17,-2.36,.964),.433)
    else:
        u=1-(1-sm((f-234)/52))**2
        shot(f,(-1.449-.12*u,-.594,2.055+.059*u),10.912+.874*u,10+10*u,12.67-.75*u,67,(-1.67,-1.475,2.465),.225)
for f,title in [(0,'01  /  Trois grains'),(24,'02  /  MOKA-MINI'),(48,'03  /  Hopper'),(72,'04  /  A cup arrives'),(102,'05  /  Click'),(132,'06  /  First drop'),(150,'07  /  Pour'),(186,'08  /  To the saucer'),(204,'09  /  A little heart'),(234,'10  /  Good morning')]:
    S.timeline_markers.new(title,frame=f)
for f in range(288):
    advance_beans(f)
    c=cup_pos(f);extract(f);sign_pos(f);directing(f,c)

