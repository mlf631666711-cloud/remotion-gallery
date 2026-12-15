"""Direct-drive opening and closing, continuous pack orbit, pour and carousel."""
from press import *
import press
def elliptical(x,y,w,h,c,op=1,inner=-.1):
    draw(5,x,y,w,h,0,c,op,(inner,0,0,0))
def foot(x,y,w,h,opacity=.84):
    draw(13,x,y,w,h,0,K,opacity)
    draw(13,x,y,w*.75,h*.42,0,K,opacity)
def plinth(x,y,wid,thickness,t):
    elliptical(x,y+22,wid+72,thickness+55,K)
    elliptical(x,y+13,wid+70,thickness+49,W)
    elliptical(x,y+3,wid+69,thickness+46,K)
    elliptical(x,y,wid+41,thickness+37,W)
    draw(12,x,y,wid,thickness,0,K,1,(t,336,0,0))
def deckshow(f,t):
    closing=f>=1560
    begin(f,V if closing else Y)
    rays(881,512,D if closing else O,chop(t)*11,23,.126,.27)
    dots(134,529,1514,K,10,.55)
    dots(1760,847,1578,K,13,.61)
    a,b=0,0
    if closing:
        a=ease(t/.76)
        b=ease((t-.824)/.548)
        zoom=1.81-.946*a
        tilt=-12+17*a-2*b
        spin=-337*(1-a)**1.32
        arm=38+3*a-34*b
        cx=960-138*a;cy=540+3*a
    else:
        a=ease((t-.147)/.36)
        b=ease((t-1.207)/.793)
        zoom=.811+.112*a+1.42*b+.014*kick(t)
        tilt=-5-2*a+7*b
        spin=244*max(0,t-.436)+97*max(0,t-1.121)
        arm=3+35*a+3*t
        cx=794+172*b;cy=523+20*b
    def lay(name,x,y,w,ht=None,ang=0,sh=None,ink=None):
        dx=(x-817)*zoom;dy=(y-551)*zoom
        ang0=radians(tilt);xx=cx+dx*cos(ang0)-dy*sin(ang0);yy=cy+dx*sin(ang0)+dy*cos(ang0)
        paint(name,xx,yy,w*zoom,ht*zoom if ht else None,tilt+ang,ink,shadow=sh)
    lay('deck',975,550,1950,1100,0,(-23,26,K))
    lay('record',817,551,1081,None,spin,(6,9,K))
    lay('knob',174,154,142,None,t*32,(4,8,K))
    for i in range(2):
        lay('slide',1670+134*i,603+110*sin(3*t+i*3.16)+wig(t)*7,103,None,0,(6,6,K))
    for i in range(2):
        for j in range(23):
            h=seg(19+4*sin(t*14.8+i)-j,0,2)
            col=[V,Y,O][j//8] if h>.3 else '#433d54'
            lay('strip0',143+i*65,716-17.8*j,52,16,0,None,col)
    # Position the head by rotating about the horizontal bearing.
    alpha=radians(arm)
    lay('needle',1472-323*sin(alpha),219+323*cos(alpha),183,789,arm,(10,9,K))
    lay('knob',1472,219,209,None,-arm,(6,9,K))
    lay('knob',1463,643,154,None,arm,(6,8,K))
    lay('checker',1264,93,442,None,19)
    lay('tape',762,1031,584,None,-9)
    if closing:
        if t>.92:
            u=ease((t-.92)/.46)
            paint('sleeve',2099-933*u,545+136*(1-u),803,a=15-22*u,shadow=(-18,22,K))
            tape(1386,201,278*u,-4)
        if t>1.27:transition(t-1.27,.231,O,-.34)
    else:
        p=ease((t-.171)/.521)
        paint('sleeve',609-1371*p,545-203*p,838,a=-11-22*p,shadow=(26,21,K))
        tape(424-1391*p,158-98*p,292,-23-p*11)
        if t<1.48:
            m=smack(t-.405,.244)*(1-ease((t-1.15)/.24))
            paint('numstar',1635,767,352*m,a=11+wig(t),shadow=(11,13,K))
            paint('thunder',291,308,262*m,a=-9+wig(t))
        if t>1.741:
            u=ease((t-1.741)/.259)
            can('open',0,cx,546,1284*u,-32-71*(1-u),K,(-24,22))
    twinkle(t,[(342,753,131),(1004,157,127),(1620,385,109),(1342,879,117)])
def revolve(f,t):
    begin(f,'#fff3d5')
    x=948+72*sin(2.12*t-1.0)
    z=t*60;phase=pose('turn',t)[1]
    q=chop(t);k=kick(t)
    # Cross-cut strips follow the two inks as the pack turns. Ground disc is camera-matched.
    rip(-95+121*sin(t*2.07),493,2252,1478,-68,V,3,29)
    rip(1961+104*sin(2*t),491,2466,1569,-66,O,1,31)
    dots(87,700,1264,K,11,.59)
    dots(1872,402,1072,K,13,.52)
    dots(928,408,1141,MEL,13,.41)
    s=out(t/.276)
    paint("circle",x,501,1026*s,879*s,-15+wig(t)*.35,V)
    paint('type12',1578+16*sin(t*2),431,498,564,9,Y,op=.98,shadow=(9,12,K))
    paint('mark',343-14*sin(2*t),391,602,416,-13,W,shadow=(-7,11,K))
    paint('checker',1710,68,682,a=16)
    cross(87,78,W,61);cross(1823,1001,K,53)
    paint('barcode',163,1007,218,59,-9,W)
    platew=430+7*sin(pi*t/3)
    # Camera projection of the lowest point of the aluminium foot.
    elev=radians(pose('turn',t)[0]);bottom=platew*(75.3*cos(elev)+23.7*sin(elev))/82
    bottom*=353/(353+75.3*sin(elev)-23.7*cos(elev))
    ground=921+12*sin(t*1.5)
    cy=ground-bottom
    stretch=1+.027*k
    plinth(x,ground-36,1337*stretch,200+118*sin(elev*4.1),radians(phase)*.87)
    foot(x+35,ground-20,551,104)
    # A large unmasked photo from seam to seam.
    can('turn',z,x,cy,platew,0,None)
    if t<1.14:
        l=smack(t-.254,.219)*(1-ease((t-.934)/.176))
        paint('thunder',1321,678,l*215,a=11+wig(t))
        paint('arrow',451,718,532*l,248,-18+wig(t),Y)
    elif t<2.2:
        l=smack(t-1.1,.22)*(1-ease((t-1.984)/.19))
        paint('orange',485,618,380*l,a=-19+wig(t),shadow=(-15,15,K))
        tape(399,492,229*l,-35)
        paint('arrow',1405,706,586*l,242,165+wig(t),K)
    else:
        l=smack(t-2.1,.27)
        paint('bolt',512,686,175*l,a=8+wig(t),c=Y,shadow=(12,9,K))
        paint('cursive',1457,731,508*l,a=-17+wig(t),shadow=(-9,11,K))
    twinkle(t,[(673,230,102),(1197,745,95),(1418,342,163),(366,749,124)])
    if t>2.824:transition(t-2.824,.178,Y,.389)
def pour(f,t):
    begin(f,V)
    q=chop(t);b=ease((t-.267)/1.21)
    rays(1054,556,D,q*-9,25,.142,.34)
    rip(230,875,2543,756, -71,Y,0)
    dots(248,925,1421,O,12,.77)
    dots(1862,611,1820,K,14,.53)
    rip(1817,917,1649,548,-37,O,3)
    paint('slice',1777,908,737+53*sin(t*4),a=51*t,shadow=(-16,7,W))
    tape(1756,130,489,24,1)
    for i in range(23):
        r=random.Random(91*i)
        xx=r.choice([r.uniform(169,667),r.uniform(1488,1962)])
        yy=(r.uniform(0,1280)-t*r.uniform(128,670))%1260-90
        bubble(xx,yy,r.uniform(23,79),r.uniform(-40.,30.),V)
    # Swing the camera down the flow and land on the ice.
    wd=1741-324*out(t/.53)+361*b
    x=930-107*b
    y=777-261*out(t/.6)-152*b
    # Keep the two cropped parts safely outside the screen.
    shot=plate('jet',min(56,t*30))
    paint(shot,x+16,y+13,wd,c=K)
    paint(shot,x,y,wd)
    p=smack(t-.323,.25)
    paint('xice',358,697,488*p,230*p,-12,K,shadow=(-9,11,W))
    paint('scribble',374,866,543*p,105*p,-11,V)
    paint('arrow',440,444,512*p,207*p,-11+wig(t),K)
    paint('thunder',1553,311,193*smack(t-.113),a=21+wig(t),shadow=(7,14,K))
    twinkle(t,[(1283,658,115),(847,736,92),(1215,285,102),(624,984,104)])
    if t>1.725:
        u=seg(t,1.725,2)**2.45
        paint('wedge',1901-1260*u,658-u*167,2885*u,a=-15+68*u,shadow=(-12,15,W))
    if t>1.818:transition(t-1.818,.193,Y,-.5)
def serve(f,t):
    begin(f,O)
    p=out(t/.385)
    # The paper sun and record make one countertop for both objects.
    dots(282,283,1320,K,13,.45)
    dots(1803,654,1371,K,13,.52)
    rip(644,387,2649,1662,-17,Y,1,29)
    rip(1688,542,2412,1225,-75,V,3,22)
    rays(943,592,MEL,chop(t)*4,24,.111,.088,.38)
    paint('type2',950,390,1910,589,-6,W,op=.94,shadow=(-7,10,K))
    paint('slice',460,577,755,a=-33*t,shadow=(-17,18,W))
    paint('slice',1536,680,548,a=53*t,shadow=(-13,15,W))
    plinth(977,963,1655,221,.7*t)
    # Keep each bottom on the same vinyl support while preserving the height difference.
    x=1193+305*(1-p)-7*t
    y=613+6*sin(t*4.)
    foot(x,952,611,118)
    paint(plate('glass',44*ease(t/2)),x,y,501,757)
    x=782-316*(1-p)+12*t
    h=452
    elev=radians(pose('serve',t*.75)[0])
    bottom=h*(75.4*cos(elev)+23.5*sin(elev))/82*(353/(353+75*sin(elev)-23*cos(elev)))
    foot(x,950,506,110)
    can('serve',min(89,t*45),x,960-bottom+2,h,-12*(1-p),None)
    paint('wedge',1532,895,513+20*sin(4*t),a=21-7*t,shadow=(-13,8,W))
    paint('cursive',353,818,525*smack(t-.348),a=-16+wig(t),shadow=(-8,10,W))
    paint('numstar',1639,268,339*smack(t-.178),a=16+wig(t),shadow=(10,13,K))
    tape(194,69,628,-18,1)
    twinkle(t,[(473,302,150),(962,419,106),(1362,341,161),(1068,744,87),(1674,650,123)])
    if t>1.804:transition(t-1.804,.196,V,.431)
def slogan(f,t):
    begin(f,K)
    rip(88,338,2106,1541,-28,V,2)
    rip(1799,844,2139,1472,-29,O,1)
    dots(148,256,1170,W,10,.46)
    dots(1782,915,1410,K,11,.69)
    q=chop(t)
    paint('burst',978,542,1131+67*kick(t),854+54*kick(t),17*q,Y,shadow=(-13,20,K))
    paint('bolt',964,542,610,1048,8+wig(t),K)
    p=smack(t,.192)
    x=945-408*ease((t-.239)/.221)
    paint('pitch0',x,414,924*p,526*p,-11+wig(t),shadow=(-18,21,K))
    p=smack(t-.351,.192)
    paint('pitch1',1372,655,922*p,522*p,-10+wig(t),shadow=(-16,19,K))
    paint('scribble',1359,924,744*p,120,-8,Y)
    tape(320,942,984,11,1)
    twinkle(t,[(430,159,132),(1449,308,101),(1143,946,121),(801,720,153)])
    if t>.825:transition(t-.825,.175,O,-.47)
def orbit(f,t):
    begin(f,K)
    j=chop(t);k=kick(t)
    rays(956,536,D,12+j*21,26,.153,-.64,.91)
    dot(960,543,1124+23*k,V)
    dots(960,529,1366,K,13,.446)
    for i in range(3):
        z=(t*.6+i/3)%1.
        dot(960,540,729+1250*z,[P,Y,O][i],.992-.014*z,.49*(1.-z))
    paint('xring',974,242,2044,444,-5,W,op=.98,shadow=(16,13,V))
    paint('xe',950,828,1917,539,-5,Y,op=.98,shadow=(16,14,O))
    # Project the elliptical orbit into the camera. Sort near and far elements around the 3D plate.
    parts=[]
    for i in range(19):
        a=pi*2*i/19+2*pi*(t*.524+.057*sin(t*4.2))
        z=sin(a);d=1./(1.-.229*z)
        xx=758*cos(a);yy=337*z
        tilt=.42*sin(t*2.6)-.187
        x=961+(xx*cos(tilt)-yy*sin(tilt))*d
        y=542+(xx*sin(tilt)+yy*cos(tilt))*d
        sz=(154+13*cos(i*21))*d*(1+.17*z)
        parts.append((z,x,y,sz,i))
    parts.sort()
    def spin(p):
        z,x,y,sz,i=p
        if i%3==0:paint('wedge' if i%2 else 'slice',x,y,sz*1.34,a=(66+42*i)-t*(104+9*i),shadow=(-7*(1+.2*z),8*(1+.2*z),W))
        elif i%4==0:paint('bolt',x,y,sz*.57,a=i*33+t*184,c=O if i%3==1 else Y,shadow=(6,6,K))
        else:bubble(x,y,sz*(.4+.19*sin(53*i)),t*.7,P if i%2 else O)
    for p in parts:
        if p[0]<0:spin(p)
    a=61-78*out(t/.788)+18*ease((t-1.24)/.65)
    width=823-351*out(t/.446)+34*sin(t*3.5)
    can('spiral',t*60,957+24*sin(t*5),535+31*sin(t*3),width,a,K,(-14,19),10)
    for p in parts:
        if p[0]>=0:spin(p)
    twinkle(t,[(442,680,174),(729,266,102),(1277,627,162),(1452,376,101)])
    if t>1.759:transition(t-1.759,.239,O,.42)
