"""ZAP! 01 / FIZZ ON THE ONE — fifteen bars of cut paper and aluminium."""
from press import *
import press
from newshots import deckshow,revolve,pour,serve,slogan,orbit,plinth
def intro(f,t):
    begin(f,V)
    q=chop(t);k=kick(t);rel=ease((t-.42)/.55)
    rays(970,536,D,q*10,28,.121,.127)
    dots(104,453,1240,K,12,.63,.8)
    dots(1720,1002,1370,K,11,.56,.83)
    rip(-127+263*rel,112,1815,658,-39,O,1)
    rip(1834,928,1660,720,-44,Y,2)
    tape(22,581,683,-41,1);tape(1811,500,510,-42)
    sz=(1560-800*rel)*(1+.024*k)
    paint('vinyl',965,537,sz,a=180*t,shadow=(-19,15,W))
    p=smack(t-.69,.316)
    paint('mark',938,518,p*1856,p*911,-7+wig(t)*.36,Y,shadow=(6,24,K))
    if t<.84:
        n=ease((t-.48)/.31)
        paint('logo',329-712*n,217,529,291,-13,shadow=(-21,18,K))
        paint('arrow',312-530*n,544,389,a=-14+wig(t),c=W)
        paint('thunder',1603+552*n,423,278,a=17+wig(t))
        bar(1594+641*n,865, -17,K,W,1451,117,137*t)
    a=-32+out(t/.48)*14+rel*40-sin(t*4)*4
    fin=seg(t,1.83,2)**2
    width=(1284-160*out(t/.35)-642*rel)*(1+fin*1.2)
    y=546+31*(1-rel)*sin(5.34*t)-16*rel*sin(5*t)
    x=961+39*sin(4.36*t)*rel
    can('open',t*60,x,y,width,a,K,(-24,23),int(11*rel))
    if t<.84:paint('badge',431-712*n,371,180,a=-13,shadow=(4,7,K))
    paint('numstar',1566,742,455*smack(t-1.043,.21),a=9+wig(t),shadow=(13,12,K))
    if t>1.1:
        m=smack(t-1.124,.22)
        paint('barcode',274,928,307*m,a=-9,c=K)
        tape(382,829,217*m,19)
    twinkle(t,[(710,223,110),(1260,773,172),(1519,165,154),(576,772,184),(1170,89,65)])
    if t>1.857:transition(t-1.857,.158,O,-.48)
def yell(f,t):
    begin(f,Y)
    q=chop(t)
    rays(424,602,MEL,q*-13,25,.139,.17,.93)
    dots(1523,201,1294,O,12,.68)
    rip(1700,1066,2518,638,-20,V,2)
    rip(198,56,1734,399,-15,K,3)
    for i in [3,2,1]:
        paint('mouth',410-109*i,553+18*i,879+35*kick(t),a=6-4*i+wig(t),c=[K,O,V,W][i])
    m=1.73-.73*out(t/.205)+.051*kick(t)
    paint('mouth',398+wig(t)*6,562,841*m,a=13+wig(t)*1.55,shadow=(15,21,K))
    for i in range(4):
        paint('bolt',765,243+136*i,(112+50*(i%2))*smack(t-i*.03),a=-61+i*24,c=Y,shadow=(-9,7,K))
    a=-10+wig(t)*.6
    x=1318+665*(1-out((t-.05)/.177))
    for i in (2,1):paint('mark',x+11*i,455+i*64,1050,549,a,[K,V,O][i])
    paint('logo',x,465,1075,590,a,shadow=(11,18,K))
    paint('badge',1599,762,354*smack(t-.418),a=8-wig(t),shadow=(12,13,K))
    tape(1775,76,414,17,1)
    paint('scribble',1160,890,616*smack(t-.272),a=-8,c=W)
    twinkle(t,[(818,312,152),(1124,161,92),(1707,569,95),(811,919,96)],W)
    if t>.823:transition(t-.823,.18,V,-.328)
def detail(f,t,close=False):
    begin(f,O if not close else Y)
    j=chop(t);a=-22-8*t if not close else 16+11*t
    rays(993,595,Y if not close else O,15-j*10,24,.12,.12)
    dots(215,551,1461,K,11,.7)
    rip(1715,521,2262,822,-62,V,3)
    paint('type5',240+75*t,762-170*t,3451,89,-62,K)
    paint('type5',1736-66*t,374+130*t,3266,90,-62,Y)
    x=1002+182*sin(t*5-2.57);y=578-91*t
    size=1550 if not close else 1995+182*t
    tx=plate('flash' if close else 'macro',t*60)
    for i in [2,1]:paint(tx,x-i*73,y,size,a=a,c=[W,K,V][i],riso=(i==2))
    paint(tx,x,y,size,a=a)
    if not close:
        l=smack(t-.065,.22)
        paint('eyes',1519+127*(1-l),241,457*l,a=13+wig(t),shadow=(-11,13,K))
        tape(1666,101,273,17)
        paint('arrow',398,868,547*smack(t-.349),a=3+wig(t),c=K)
        paint('cursive',375,631,545*smack(t-.512),a=-14+wig(t),shadow=(-8,14,W))
        paint('bolt',1690,836,232*smack(t-.375),a=9+wig(t),c=Y)
    twinkle(t,[(590,167,152),(1371,779,201),(1476,637,91),(433,907,132)])
    if not close and t>.803:
        m=seg(t,.803,1)**2.5
        paint('slice',960+280*(1-m),545,1834*m,a=t*217,shadow=(-14,17,W))
    if close and t>.367:transition(t-.367,.135,V,.53)
def cutfruit(f,t):
    begin(f,V)
    s=chop(t);x=966
    rays(x,539,D,s*15,31,.195,.36)
    dots(228,718,1213,K,14,.62)
    dots(1588,204,1631,K,12,.63)
    bar(937,130,-8,Y,K,2467,137,-215*t)
    bar(975,960,-8,Y,K,2467,137,273*t)
    u=out((t-.39)/.41)
    m=1.64-.64*out(t/.235)+.077*kick(t)
    paint('vinyl',x,540,1100*m,a=264*t)
    rot=-.04
    if t<.39:
        paint('slice',x,534,898*m,a=227*t,shadow=(-9,13,W))
        paint('circle',x,546,1321*m,1068*m,-35+wig(t),W)
        paint('eyes',x,457,482*smack(t-.065),a=-6+wig(t),shadow=(8,7,K))
        paint('scribble',957,730,452*smack(t-.136),a=-13+wig(t),c=K)
    else:
        for z in [1,-1]:
            xx=960+z*712*u;yy=536+z*124*u
            paint('slice',xx,yy,865,a=86+z*u*19,shadow=(-13,11,W),clip=(xx if z>0 else -1600,-800,xx if z<0 else 3690,1840))
    if t>.348:
        m=smack(t-.351,.23)
        paint('citrus',961,546,1382*m,449*m,-10+wig(t)*.35,shadow=(-17,18,K))
        for i in [-1,1]:
            paint('wedge',976+668*i*u,543-438*i*u,(365+81*kick(t))*m,a=86+104*i*t,shadow=(-9,11,W))
    twinkle(t,[(399,203,156),(1589,845,179),(580,894,87),(1302,252,130)],W)
    if t>.854:transition(t-.854,.154,O,-.5)
def flavour(f,t):
    begin(f,O)
    k=kick(t);j=chop(t)
    dots(1281,225,1780,K,13,.41,.72)
    rip(1501,1021,2778,740,-12,Y,1)
    rip(103,420,2433,1278,-59,V,2)
    rays(533,498,D,j*-9,21,.112,.095,.66)
    dots(20,989,1511,K,11,.58)
    tape(1503,1007,1012,7,1)
    paint('slice',241-85*t,408-43*t,829+k*54,a=-56*t,shadow=(15,18,W))
    paint('wedge',1610,105,531+25*k,a=35-32*t,shadow=(-11,12,W))
    p=out(t/.366)
    angle=47-61*p-3*t
    can('lime',t*60,578-531*(1-p)+43*t,533-29*sin(4*t),499+60*(1-p),angle,K,(24,25),9)
    l=smack(t-.185,.233)
    paint('type2',1244,196,590*l,181*l,-11,K,shadow=(-6,8,W))
    paint('scribble',1247,334,701*l,a=-10,c=Y)
    for i in range(3):
        r=smack(t-.142-i*.12,.208)
        a=[-10,3,-12][i]+wig(t)*.6
        x=1011+i*326+2.5*wig(t);y=561-i*40+10*sin(i+.22)
        paint('fruit'+str(i),x,y,382*r,443*r,a,shadow=(12,22,K))
        if i==0:tape(x-82,y-164,188*r,-21)
        if i==2:tape(x+86,y+157,173*r,21)
    paint('arrow',1281,807,532*smack(t-.59),186,172+wig(t),K)
    paint('wedge',126+138*out(t/.65),961+20*t,537,a=35+15*t,shadow=(-12,13,W))
    twinkle(t,[(111,519,124),(696,184,87),(740,831,151),(1693,764,159),(1734,865,75)])
    if t>1.335:transition(t-1.335,.179,V,.46)
def zero(f,t):
    begin(f,Y)
    q=chop(t);k=kick(t)
    rip(1610,553,2522,1345,-76,V,0)
    dots(1668,743,1617,K,12,.62)
    dots(34,883,1149,O,12,.75)
    paint('mark',1422,1011,1258,733,-13,P)
    tape(312,19,816,-13,1)
    bar(1844,291,-77,W,K,2265,104,232*t)
    ang=19-36*out(t/.52)+6*t
    can('zero',t*60,1448+380*(1-out(t/.31))-24*t,401+94*t,1032,ang,K,(31,19),5)
    paint('circle',339,438,780*smack(t-.465),836,-19+wig(t),V)
    m=smack(t,.23)
    paint('zero',350,471,554*m,637*m,-9+wig(t),shadow=(-13,20,K))
    paint('sugar',826+83*(1-m),502,458*smack(t-.15),a=5+wig(t)*.5,shadow=(-12,17,K))
    if t>.252:
        p=smack(t-.252)
        paint('strip0',602,877,806*p,282*p,-6,K,shadow=(-4,12,O))
        paint('type1',605,872,662*p,97*p,-6,W)
        tape(963,832,147*p,29)
    twinkle(t,[(125,606,112),(512,235,151),(973,650,114),(1453,846,130)],W)
    cross(83,1002);cross(1045,69)
    if t>1.254:
        p=seg(t,1.254,1.5)**2.65
        dot(350+610*p,471+69*p,2722*p,V)
        dot(350+610*p,471+69*p,2332*p,K)
        dot(350+610*p,471+69*p,1448*p,Y)

def carbon(t,n,front=False):
    rng=random.Random(631 if front else 233)
    for i in range(n):
        size=rng.uniform(14,62) if not front else rng.uniform(60,162)
        x=rng.uniform(-60,1950)
        if front and 680<x<1260:continue
        y=rng.uniform(-500,1300)
        v=rng.uniform(75,425)
        y=((y-t*v+180)%1480)-180
        x+=sin(t*3+i*2)*43
        bubble(x,y,size*(1+.10*sin(t*6+i)),rng.uniform(-20,20),[V,Y,O,P][i%4])
def tabpop(f,t):
    begin(f,V)
    k=kick(t)
    rays(960,489,K,6+chop(t)*11,27,.218,-.61)
    dots(1647,65,1090,P,14,.46,.85)
    dots(393,790,1297,P,13,.56,.97)
    r=out(t/.219)
    m=1676-327*r+102*sin(t*7)+275*seg(t,.425,.5)**2
    can('click',t*60,951,622,m,15-21*r-11*t,K,(14,22),13)
    for i in range(11):
        ang=(-45+i*14)*pi/180
        p=smack(t-.231-i*.004,.109)
        z=out((t-.19)/.439)
        bubble(961+z*844*cos(ang),720-z*1028*sin(ang),p*(72+66*cos(i*16)),0,Y)
    paint('thunder',291,374,271*smack(t-.018),a=76+wig(t),shadow=(-11,12,K))
    paint('pop',1496,768,636*smack(t-.248,.137),a=-13+wig(t),shadow=(14,16,K))
    twinkle(t,[(792,141,127),(356,789,167),(1523,407,165)],W)
def fizz(f,t):
    begin(f,K)
    j=chop(t);k=kick(t)
    rip(999,538,2550,1047,-8,V,0,25)
    rays(980,545,D,2+j*9,32,.124,.339)
    dots(71,549,1035,O,11,.714)
    dots(1886,510,1373,O,14,.638)
    dots(948,557,1705,P,15,.59)
    carbon(t,99)
    p=out(t/.58)
    x=947+47*sin(t*3.2)
    ang=-22+47*p-7*t
    for i in [0,1]:
        l=smack(t-.263-.188*i,.219)
        paint('han'+str(i),[398,1515][i],[540,551][i],587*l,a=[-12,8][i]+wig(t)*.4,shadow=(-12,15,K))
    for i in range(27):
        rng=random.Random(i+13);a=rng.uniform(0,pi*2)
        v=rng.uniform(245,1184)
        b=out((t-rng.uniform(0,.22))/.84)
        bubble(953+cos(a)*b*v,585+sin(a)*b*v-201*t,rng.uniform(19,102)*smack(t-.053),0,P)
    s=1343-881*p
    can('pop',t*60,x,537+59*(1-p)+11*sin(6*t),s,ang,K,(-24,13),8)
    carbon(t,14,True)
    l=smack(t-.653)
    paint('strip1',1410,898,752*l,194*l,-7,K)
    paint('type0',1410,897,595*l,51*l,-7,W)
    twinkle(t,[(236,331,186),(1588,250,161),(594,821,189),(1346,740,94),(774,139,104)])
    if t>1.322:transition(t-1.322,.182,O,.37)
def soundbox(f,t):
    begin(f,Y)
    q=chop(t);k=kick(t,.17);sn=kick(t+.25,.12)
    rays(920,627,MEL,q*-8,29,.144,.107)
    rip(1032,727,2875,847,-8,V,3)
    dots(90,526,1250,K,12,.8)
    dots(1785,395,1208,K,12,.72)
    bar(943,976,6,K,Y,2404,129,270*t)
    bar(850,978,-5,W,K,2460,105,-284*t)
    tape(32,90,782,-42,1);tape(1907,861,671,-38,1)
    for i in (0,1):
        xx=268+i*1384
        paint('han'+str(i+2),xx,422+31*i,434*smack(t-.106*i),a=[-12,12][i]+wig(t),shadow=(11,11,K))
        paint('bolt',222+i*1467,808,167*smack(t-.24),a=([57,-13][i]+wig(t)),c=Y,shadow=(10,9,K))
    s=(.44+.458*smack(t,.22)+.045*k+.017*sn)
    a=-9+wig(t)*1.37+7*t
    x=959+10*wig(t);y=564-47*k+18*sn
    paint('box',x,y,1235*s,a=a,shadow=(-19,24,K))
    for i in [0,1]:
        ox=(-377+i*759)*s;oy=202*s
        xx=x+ox*cos(radians(a))-oy*sin(radians(a))
        yy=y+ox*sin(radians(a))+oy*cos(radians(a))
        sz=(331+89*k+47*sn)*s
        dot(xx,yy,sz+17*s,W)
        paint('slice',xx,yy,sz,a=(1 if i else -1)*152*t)
        dot(xx,yy,sz*.254,K)
        dot(xx,yy,sz*.109,Y)
    paint('logo',x,y+179*s,301*s,166*s,a-7)
    twinkle(t,[(181,617,162),(1614,614,158),(423,819,117),(1440,147,85)])
    if t>1.344:
        p=seg(t,1.344,1.533)**2
        paint('burst',959,524,1921*p,a=-35*t,c=O,shadow=(24,27,K))
def mascotshot(f,t):
    begin(f,V)
    rays(963,548,D,chop(t)*25,25,.168,-.06)
    dots(104,366,1311,K,15,.59)
    dots(1852,809,1447,K,14,.74)
    for i in [0,1]:
        paint('type3',952,217+625*i,2180,572,7-16*i,Y,shadow=(19,22,K))
    m=.56+.44*smack(t,.16)+seg(t,.295,.5)**3*2.5
    paint('burst',964,537,m*1416,a=t*45,c=W,shadow=(10,16,K))
    paint('orange',960,510,866*m,a=-23+64*t+wig(t),shadow=(-21,19,K))
    for i in [0,1]:
        paint('bolt',345+1224*i,560,224,a=67+109*i+wig(t),c=O,shadow=(11,10,K))
    twinkle(t,[(724,301,129),(1156,426,230),(1247,298,85)])
def group(f,t):
    begin(f,V)
    k=kick(t);j=chop(t)
    rays(952,465,D,j*9,23,.098,-.12)
    rip(173,532,2020,1012,-78,Y,1)
    rip(1726,569,1974,961,-78,O,3)
    dots(1074,654,1159,P,12,.48)
    dots(1835,188,1239,K,12,.53)
    dots(89,968,1112,O,13,.63)
    for i in (0,1):
        paint('type12',279+i*1387,589-112*i,809,996,13,[O,Y][i])
    paint('mark',979,598,1112,593,-9,W)
    tape(93,68,729,-38,1);tape(1898,1011,693,-37,1)
    first=out(t/.31)
    for i in [0,1]:
        u=t-.117-.178*i
        if u>0:
            h=out(u/.332)
            a=[-18,22][i]+(4 if i else -4)*sin(u*4)
            x=[392,1538][i]+[1,-1][i]*(1-h)*408
            y=[536,544][i]+[1,-1][i]*1101*(1-h)+44*cos(t*4+i)
            can('trio',u*60,x,y,391+19*k,a,K,(-19,16),8)
    x=960+24*sin(t*5)
    m=486+22*k+1037*seg(t,1.292,1.50)**2.75
    can('trio',t*60,x,535+22*sin(4*t),m,(-44+40*first)+8*sin(t*4.2),K,(-19,22),9)
    if t>.555:
        for i in [0,1]:
            q=smack(t-.551-.14*i,.19)
            paint('thunder',613+i*666,351+368*i,198*q,a=17-29*i+wig(t))
    twinkle(t,[(169,312,135),(448,837,142),(848,125,135),(1217,209,93),(1633,829,112),(1397,906,95)])
def endcard(f,t):
    begin(f,V)
    t=(t if t<1.5 else 1.5+.415*(1-(1-clamp((t-1.5)/.66))**1.62))
    q=chop(min(t,1.765));k=kick(min(t,1.742))
    # A final offset-printed poster. The can and type sit on separate thirds.
    rays(1377,522,D,q*5,25,.163,.118)
    dots(1740,190,1511,K,12,.50,.8)
    rip(187,567,2276,1844,-76,Y,1,24)
    dots(241,1063,1605,O,12,.74)
    dots(951,4,959,O,11,.424)
    rip(1839,1001,1960,558,-23,O,0)
    tape(67,81,724,-28,1)
    tape(1811,739,465,-24,0)
    a=out(t/.453);p=smack(t-.018,.345)
    paint('vinyl',1429+468*(1-a),533,987,a=32+119*ease(t/1.88),shadow=(-9,14,W))
    paint('slice',1790+529*(1-a),634+32*sin(2*t),571+10*k,a=-43*t,shadow=(-17,17,W))
    paint('logo',594-736*(1-a),360-5*sin(t*6),925*p,500*p,-9,shadow=(-12,16,O))
    paint('badge',878,613,317*smack(t-.271,.21),a=-12,shadow=(-9,9,K))
    l=smack(t-.454,.279)
    paint('strip2',598,856,921*l,266*l,-5,K,shadow=(-11,15,V))
    paint('type4',598,854,794*l,81*l,-5,W)
    tape(137,919,141*l,-39)
    paint('scribble',679,986,485*smack(t-.63),99,-4,V)
    paint('thunder',1752,225,205*smack(t-.31),a=12+wig(t))
    m=475+84*(1-a)+4*ease(t/1.86)
    x=1375+623*(1-a)+12*sin(t*3.85)
    y=539-21*sin(t*3.43)
    can('final',t*60,x,y,m,36-21*a-4*t,K,(-26,25),11)
    paint('wedge',1656+644*(1-out((t-.266)/.412)),955-14*sin(t*3),416,a=21+4*t,shadow=(-11,12,W))
    twinkle(t,[(1149,235,109),(1563,785,128),(1046,698,112),(1676,347,102),(199,639,92)],W)
    g=seg(t,1.48,1.88)
    sparkle(1323+197*g,361-43*g,189*sin(pi*g)**2,-14+47*g,W)
    sparkle(995,550,97*sin(pi*g)**3,22*g,W)
    cross(1824,99,W,46)
def direct(f):
    t=f/60.
    if f<120:deckshow(f,t)
    elif f<240:intro(f,t-2)
    elif f<420:revolve(f,t-4)
    elif f<480:detail(f,t-7)
    elif f<540:cutfruit(f,t-8)
    elif f<630:flavour(f,t-9)
    elif f<720:zero(f,t-10.5)
    elif f<750:tabpop(f,t-12)
    elif f<840:fizz(f,t-12.5)
    elif f<960:pour(f,t-14)
    elif f<1080:serve(f,t-16)
    elif f<1140:yell(f,t-18)
    elif f<1200:slogan(f,t-19)
    elif f<1290:soundbox(f,t-20)
    elif f<1320:mascotshot(f,t-21.5)
    elif f<1440:orbit(f,t-22)
    elif f<1530:group(f,t-24)
    elif f<1560:detail(f,t-25.5,True)
    elif f<1650:deckshow(f,t-26)
    else:endcard(f,t-27.5)
def frame(f):
    direct(f)
    return end(.85+.38*kick(f/60.))
def export(path,size=1920,renderwidth=2304,first=0,last=1800,proof=False):
    press.PREVIEW=proof
    init(renderwidth)
    audio='art/ZAP-30.wav'
    cmd=['ffmpeg','-y','-loglevel','error','-f','rawvideo','-pix_fmt','rgb24','-s',str(press.w)+'x'+str(press.h),'-r','60','-i','-', '-ss',str(first/60),'-i',audio,'-t',str((last-first)/60),
         '-vf',f'scale={size}:-2:flags=lanczos:out_color_matrix=bt709:out_range=tv,format=yuv420p',
         '-color_range','tv','-color_primaries','bt709','-color_trc','bt709','-colorspace','bt709',
         '-c:v','libx264','-threads','9','-preset','ultrafast' if proof else 'fast','-crf','20' if proof else '16','-tune','grain',
         '-metadata','title=ZAP! 01  /  零糖柑橘味气泡能量饮','-af','volume=-1.1dB','-c:a','aac','-b:a','256k','-ar','48000','-movflags','+faststart',path]
    p=subprocess.Popen(cmd,stdin=subprocess.PIPE)
    t0=time.time()
    try:
        for f in range(first,last):
            img=frame(f)
            p.stdin.write(img.tobytes())
            if f%30==0: print(f,'%.1fs'%(time.time()-t0),press.fallbacks,flush=True)
    finally:
        p.stdin.close()
        if p.wait():raise RuntimeError('encode failed')
if __name__=='__main__':
    if sys.argv[1]=='preview':
        export('check/animatic-30.mp4',960,960,proof=True)
    elif sys.argv[1]=='frames':
        press.PREVIEW='--approx' in sys.argv
        init(1920)
        for k0 in sys.argv[2:]:
            if k0.isdigit():cv2.imwrite('check/view'+k0+'.jpg',frame(int(k0))[:,:,::-1],[cv2.IMWRITE_JPEG_QUALITY,96])
    elif sys.argv[1]=='master':
        export('film/ZAP-01-30-Master.mp4',1920,2304)
    elif sys.argv[1]=='poster':
        init(2880)
        cv2.imwrite('film/ZAP-01-30.jpg',frame(1782)[:,:,::-1],[cv2.IMWRITE_JPEG_QUALITY,97])

