from common import *
from horizon import paints, ocean, meteor
@lru_cache(400)
def curve(nodes,n=23):
    return tuple(bez(nodes,n))
def whale(im,t,x0,y0,scale=1,ang=0,night=1,detail=True,trail=True):
    # Humpback, in a travelling local frame. Motion propagates down the peduncle.
    v=t*3.05
    a=ang*pi/180;ca,sa=cos(a),sin(a)
    def spine(x):
        u=max(0,x/263)
        return (29*sin(v-4.6*u)+6*cos(v*1.7-5.5*u))*u**2.58
    ytail=spine(263)
    rot=math.atan((ytail-spine(255))/8)
    def pt(x,y):
        if x>=263:
            b=x-263
            x=263+cos(rot)*b-sin(rot)*y
            y=ytail+sin(rot)*b+cos(rot)*y
        else:
            q=spine(x)
            b=min(1,x/236)
            x-=y*(spine(x+2)-q)*.44*b
            y+=q
        return x0+scale*(x*ca-y*sa),y0+scale*(x*sa+y*ca)
    if trail:
        # flowing bands sweep out from behind the flukes
        u,w=pt(267,0)
        k=scale**.45
        if u<530 and w<365:
            fx=canvas();fd=ImageDraw.Draw(fx);r=random.Random(334)
            for j,c in enumerate(['50f7ff','5dfffb','f7d089','73baff','99f6fa','ffb873','ad90fc']):
                line=[]
                for i in range(140):
                    f=i/139
                    q=i*2.6
                    xx=u+q
                    yy=w+q*sa*.57+k*(13*sin(v-j*.7-q*.023)+6*cos(v*.58+q*.041+j*2)+5*(j-3))*(1+f*.58)
                    line.append((xx,yy))
                    if i>0:
                        path(fd,line[-2:],(*col(c),round((1-f)*(.72 if j%2 else .42)*195)),1+int(not j%3))
            for i in range(156):
                f=(r.random()+t*r.uniform(.15,.32))%1
                xx=u+f*286
                yy=w+f*183*sa+k*(r.gauss(0,19)*(1+f*1.7)+18*cos(v-f*4))
                star(fd,xx,yy,max(0,round((sin(i+t*4)-.45)*4*k)),(*col(r.choice(['ffe495','ffb77c','6effff','7edaff','f8ffde'])),round((1-f)*248)))
            blit(im,fx)
            light(im,u+42,w,93,47,'249bfc',.27*night)
    # Geometry is built with cubic splines and flat stepped lighting.
    spr=canvas();d=ImageDraw.Draw(spr)
    def B(*ps):return list(curve(ps))
    def P(ps,c):poly(d,[pt(*p) for p in ps],c)
    def L(ps,c,w=1):path(d,[pt(*p) for p in ps],c,max(1,round(w*scale)))
    def O(x,y,k,c):dot(d,*pt(x,y),c,k*scale)
    ink='10153e'
    light1=mix('ffdb8c','6ffef8',night)
    light2=mix('fa8b72','47beda',night)
    # Far pectoral fin
    f=sin(v*.83+.8)
    def fin(ps,cc,dy=0):
        def fp(x,y):
            return (86+x+f*(y*.13),23+y*(.64+.14*f)+dy)
        P([fp(*p) for p in ps],cc)
    fin(B((0,0),(8,48),(38,82),(62,94))+B((62,94),(41,62),(44,17),(28,0)),ink)
    fin(B((0,2),(9,47),(39,84),(60,91))+B((60,91),(34,57),(37,30),(19,0)),'2a418b')
    fin(B((6,29),(20,69),(55,92))+B((55,92),(29,73),(24,62),(6,28)),'83caca')
    # Two unequal blades bank relative to the camera
    base=B((240,-8),(269,-8),(269,-42),(319,-47))
    tip=B((319,-47),(303,-37),(303,-17),(280,-4))+[(275,-1),(282,2)]
    bot=B((282,2),(303,7),(306,30),(318,37))+B((318,37),(278,39),(265,9),(240,6))
    P(base+tip+bot,ink)
    P(B((245,-6),(273,-7),(271,-42),(315,-45))+B((315,-45),(296,-27),(307,-22),(268,0))+B((268,0),(302,9),(297,21),(315,36))+B((315,36),(276,36),(266,7),(242,4)),'224e9c')
    P(B((255,-5),(274,-11),(273,-40),(315,-45))+B((315,-45),(284,-33),(284,-18),(255,-5)),'319ccc')
    P(B((251,4),(279,5),(287,29),(312,35))+B((312,35),(283,34),(267,9),(251,4)),'5bd0df')
    P(B((269,0),(301,8),(304,24),(314,35))+B((314,35),(299,32),(295,15),(269,0)),'1b3478')
    L(base,light1,2);L(bot,light1,1.5)
    # tapering dorsal fin
    P(B((173,-28),(199,-24),(204,-41),(219,-34))+B((219,-34),(204,-33),(202,-22),(218,-13)),ink)
    P(B((177,-27),(198,-24),(205,-38),(216,-34))+B((216,-34),(200,-29),(205,-16),(214,-13)),'2168aa')
    L(B((178,-27),(199,-26),(205,-40),(218,-34)),light1,1.7)
    # Body
    back=B((1,2),(1,-7),(31,-30),(69,-35))+B((69,-35),(92,-43),(150,-39),(194,-22))+B((194,-22),(219,-13),(248,-7),(266,-8))
    belly=B((266,5),(216,5),(170,41),(100,42))+B((100,42),(48,46),(1,24),(1,2))
    P(back+belly,ink)
    P(B((3,1),(8,-12),(56,-34),(73,-34))+B((73,-34),(120,-44),(167,-30),(203,-17))+B((203,-17),(232,-7),(255,-8),(263,-6))+B((263,-6),(222,15),(145,27),(88,28))+B((88,28),(40,26),(5,17),(3,1)),'164a92')
    P(B((2,1),(62,-27),(84,-28),(137,-28))+B((137,-28),(199,-20),(217,-7),(265,-4))+B((265,-4),(222,9),(161,30),(82,27))+B((82,27),(29,21),(4,12),(2,1)),'182c72')
    P(B((5,2),(68,-13),(70,-11),(119,-11))+B((119,-11),(169,-8),(185,9),(260,-1))+B((260,-1),(228,2),(180,28),(98,30))+B((98,30),(43,32),(8,13),(5,2)),'141e52')
    P(B((6,-3),(44,-37),(101,-45),(151,-33))+B((151,-33),(110,-37),(79,-34),(67,-28))+B((67,-28),(30,-21),(19,-10),(6,-3)),'2e8ec1')
    P(B((52,-29),(76,-40),(120,-40),(141,-34))+B((141,-34),(99,-40),(88,-33),(52,-29)),'47b5ce')
    # Ivory jaw and throat pleats
    jaw=B((2,4),(21,13),(48,7),(65,11))+B((65,11),(103,24),(169,17),(199,12))+B((199,12),(228,6),(249,6),(262,4))
    bottom=B((262,4),(216,4),(167,40),(100,40))+B((100,40),(44,43),(7,22),(2,4))
    P(jaw+bottom,'5da9c9')
    P(B((4,6),(25,17),(51,11),(76,20))+B((76,20),(103,32),(166,22),(196,16))+B((196,16),(150,34),(76,63),(13,17)),'a0dbde')
    P(B((4,7),(46,37),(81,42),(149,32))+B((149,32),(89,53),(30,37),(4,7)),'ffedb4')
    L(jaw,ink,1.8)
    L(B((3,4),(19,11),(45,6),(62,10)),'92dccb')
    for n in range(7):
        u=n/6
        L(B((8+u*49,9+u*4),(28+u*31,27-u*7),(59+u*31,40-u*13),(104+u*49,39-u*13)),mix('8cb5c0','4089b8',u),.7)
    L(back,light1,2.35)
    L(B((20,-15),(63,-39),(121,-48),(185,-25)),light2,1.1)
    L(belly,mix('ffb676','5cb7d3',night),1.08)
    O(70,5,5,'0d1135');O(70,5,3,'fc9b57');O(70,5,2,'2b1538');O(69,4,1,'ffffbf')
    L(B((61,1),(70,-3),(77,1)),'2f5a99',1)
    # patches of bioluminescence
    r=random.Random(179)
    for i in range(195 if detail else 59):
        x=r.uniform(15,240)
        a=max(.04,sin(pi*x/264))
        y=(-9+23*r.uniform(-1,.94))*a
        if x>176:y*=.65
        if 64<x<78 and y>0:continue
        h=.36+.64*((sin(3*t+i)+1)*.5)**3
        c=r.choice(['74fdff','ffe695','6cc4ff','3ae6ed','47ceef','4184d0'])
        O(x,y,r.choice((.75,.41,.36,.39)),mix('1c4690',c,h))
    cons=[(37,-9),(61,-18),(92,-15),(112,-24),(134,-9),(154,-17),(180,-8)]
    L(cons,'477caa',.55)
    for i,(x,y) in enumerate(cons):
        star(d,*pt(x,y),scale*(1.2+.85*sin(t*4+i)+1*(i%2==0)),'ffdc86','ffffbc')
    for i in range(23):
        x=13+i*3.6
        O(x,-1.56-12*sin(i*.108)+r.random()*1.25,.6,'58b5c5')
    for i in range(13):
        O(162+i*6.1,11-.63*i+sin(i*1.2)*1.5,.8,'41d7da')


    # Foreground flipper, changing angle with each stroke
    k=sin(v*.74-1)
    def finpoints(ps):
        a=.19*k-.03
        return [(x*cos(a)-y*sin(a)+96,y*(.84+.25*k)+x*sin(a)+12) for x,y in ps]
    leading=B((0,4),(6,26),(24,44),(54,54))+B((54,54),(70,59),(85,58),(101,63))
    trailing=B((101,63),(98,53),(79,40),(62,33))+B((62,33),(27,13),(36,0),(11,-4))
    P(finpoints(leading+trailing),'121b4e')
    P(finpoints(B((0,3),(15,44),(63,55),(98,61))+B((98,61),(67,39),(31,23),(26,7))+[(12,-2)]),'18488c')
    P(finpoints(B((1,5),(12,32),(34,52),(100,62))+B((100,62),(44,43),(36,48),(1,5))),'59c6d4')
    L(finpoints(leading),'a1f8e3',2)
    L(finpoints(B((4,12),(30,56),(77,54),(96,61))),'fff5c7',1)
    for i in range(20):
        x=r.randint(6,79)
        p,q=finpoints([(x,7+(x/80)**.89*45+4*sin(x*.09)+r.randint(-2,2))])[0]
        O(p,q,.72,r.choice(['639cde','59dfdb','b1fce8']))
    for x in (14,24,38,62,78,86):
        dx=x/100
        u,vv=finpoints([(x,61*dx**.5+1)])[0]
        O(u,vv,1.1,'84d1d0')
    blit(im,spr)
    if detail:
        for i,(x,y) in enumerate(cons):
            light(im,*pt(x,y),11,10,'ffc55e',.21+.19*sin(t*4+i))
        light(im,*pt(70,4),8,8,'ff9222',.44)
    return pt
if __name__=='__main__':
    for i,(t,hz,x,y,s,ang) in enumerate([(17,224,120,62,1,32),(18.87,518,63,112,1.14,6),(20.1,564,32,119,1.36,-3),(22.3,520,157,76,.38,-8)]):
        im,cx=paints(t,hz)
        ocean(im,t,hz,cx)
        whale(im,t,x,y,s,ang,ease(t,16,18))
        save_test(finish(im),'whale'+str(i))

