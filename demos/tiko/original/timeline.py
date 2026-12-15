import numpy as np
from math import pi,sin,cos,sqrt,exp,log
import moderngl as gl
import design
from score import activity
from film import Render,curve,step,mix,rotmatrix,source
ink=(.09,.088,.084)
red=(1.,.284,.064)
ivory=(.961,.951,.905)
lemon=(.815,.978,.239)
def tween(a,b,k):
    return tuple(float(mix(x,y,k)) for x,y in zip(a,b))
def zoom(a,b,k):return a*(b/a)**k
def bounce(t,a,d,s=.115):
    q=max(0.,min(1.,(t-a)/d))
    return step(0,.735,q)*(1.+s*step(.2,.76,q)*step(1.,.72,q))
def rotation(t):
    return 1.61-2.92*curve(1.62,2.45,t)+1.96*curve(2.46,3.18,t)-.41*curve(4.,5.43,t)-.76*curve(6.,7.36,t)+.83*curve(9.,10.,t)-.22*curve(14.,17.76,t)+1.19*curve(18.82,19.55,t)-2.90*curve(19.55,20.56,t)+1.84*curve(20.54,21.22,t)+.59*curve(21.22,21.98,t)-1.45*curve(25.,26.7,t)
class Film(Render):
    def extras(self):
        c=self.c
        self.planes={}
        for name in ['type','stage','tile','start','scope']:
            p=c.program(vertex_shader=source('plane.vert'),fragment_shader=source('common.glsl')+source(name+'.frag'))
            self.planes[name]=(p,c.vertex_array(p,[]))
        self.c.blend_func=(gl.SRC_ALPHA,gl.ONE_MINUS_SRC_ALPHA)
        self.cache={}
        self.time=0
        self.amp=0
    def art(self,txt,face='h',sp=0.):
        key=(txt,face,sp)
        if key not in self.cache:
            im=design.typecard(txt,360,face,sp)
            self.cache[key]=(self.tex(im),im.height/im.width)
        return self.cache[key]
    def layer(self,kind,center=(0.,0.),size=(3.556,2.),angle=0.,alpha=False,**kw):
        p,v=self.planes[kind]
        if alpha:self.c.enable(gl.BLEND)
        kw.update(center=center,size=size,angle=angle,t=self.time,jitter=self.delta,amp=self.amp,aa=1.17/self.h)
        for k,value in kw.items():
            if k in p:p[k].value=value
        v.render(mode=gl.TRIANGLE_STRIP,vertices=4)
        if alpha:self.c.disable(gl.BLEND)
    def text(self,txt,x,y,w,col=ink,face='h',sp=0.,ang=0.,h=None,opacity=1.,crop=0.,shear=0.,reveal=1.):
        if opacity<.001 or w<.0001:return
        img,f=self.art(txt,face,sp)
        img.use(1)
        if h is None:h=w*f
        self.layer('type',(x+self.delta[0],y+self.delta[1]),(w,h),ang,True,card=1,tint=col,opacity=opacity,crop=crop,shear=shear,reveal=reveal,mode=1 if txt=='logo' else 0)
    def stage(self,x=0,y=-.815,s=1.,a=1.):
        self.layer('stage',subject=(x,y),shadow=a,scale=s)
    def machine(self,z,rot=(0,0,0),center=(0,0),pivot=(0,0,0),dist=17.,variant=0):
        self.draw(self.time,z,rot,center,pivot,dist,self.dial,variant)
    def titles(self):
        t=self.time
        leave=curve(5.24,5.84,t)
        arrive=bounce(t,2.91,.71,.057)
        if arrive>.001 and leave<1.:
            ox=-1.031-1.66*leave
            self.text("logo",ox,.136+.34*(arrive-1),.946*arrive,opacity=step(0,.34,arrive))
            for j,ch in enumerate("口袋鼓机"):
                m=bounce(t,3.23+.063*j,.422,.072)
                self.text(ch,ox-.405+j*.146,-.191-.138*(1.-m),.115*m,face='b',opacity=step(0,.55,m))
            self.text('S–08',ox+.328,-.191,.282,col=red,face='d',sp=-.025,reveal=step(3.47,3.76,t))
    def hero(self):
        t=self.time
        e=curve(1.533,2.32,t)
        f=curve(2.322,3.426,t)
        g=step(3.14,5.93,t)
        h=curve(5.285,6.289,t)
        ang=tween((0,0,0),(-27,-18,-14),e)
        ang=tween(ang,(-23,24,13),f)
        ang=tween(ang,(-12,-6,5),g)
        ang=tween(ang,(-39,18,14),h)
        z=zoom(4.57,1.012,e)
        z=zoom(z,.249,f)
        z=zoom(z,.239,g)
        z=zoom(z,1.215,h)
        focus=tween((2.394,1.224,.974),(2.064,1.118,.494),e)
        focus=tween(focus,(0,0,.168),f)
        focus=tween(focus,(-2.053,-.827,.57),h)
        cx=mix(-.026,.636,f)
        cy=.04-.049*f+.040*sin((t-3.45)*2.43)*f
        if t<2.36:cx=-.026*e;cy=.04*e
        center=tween((cx,cy),(.0,0.),h)
        dist=mix(19.,12.7,h)
        self.stage(cx+.052,-.814,1.16,f*(1.-h))
        self.titles()
        self.machine(z,ang,center,focus,dist)
    def pads(self):
        t=self.time
        k=step(6.289,8.815,t)
        n=curve(6.922,8.003,t)
        q=curve(8.19,9.73,t)
        r=curve(8.945,9.791,t)
        # Skate across the bank, arc down toward the IO edge
        ang=tween((-39,18,14),(-53,-24,-14),n)
        ang=tween(ang,(0,0,0),q)
        center=(0,0)
        focus=tween((-2.053,-.827,.57),(1.784,-1.234,.575),k)
        focus=tween(focus,(0,-1.15,.663),r)
        z=zoom(1.215,.938,step(6.291,7.646,t))
        z=zoom(z,1.11,step(7.69,8.595,t))
        z=zoom(z,.527,r)
        dist=mix(12.7,44.,q)
        self.stage()
        self.machine(z,ang,center,focus,dist)
    def graphic(self):
        t=self.time
        zooming=curve(13.125,14.046,t)
        for i in (0,1,2,3,7,6,5,4):
            j=i%4;row=i//4
            start=9.687+.062*j+.027*row
            q=curve(start,start+.562,t)
            drive=step(9.686,9.842,t)
            x=mix((j-1.5)*1.64*.527,(j-1.5)*8./9.,q)
            y=mix((.5-row)*1.14*.527,(.5-row),q)
            w=mix(1.454*.527,.895,q)
            h=mix(.931*.527,1.006,q)
            if i==4:
                x=mix(x,0.,zooming);y=mix(y,0.,zooming)
                w=mix(w,3.56,zooming);h=mix(h,2.004,zooming)
            flipat={0:11.08,1:11.292,6:11.55,7:11.788}.get(i,99.)
            flip=curve(flipat,flipat+.366,t)
            glyph={0:"敲",1:"出",6:"节",7:"奏"}.get(i,'敲')
            h*=max(.004,abs(cos(flip*pi)))
            self.art(glyph)[0].use(1)
            self.layer("tile",(x+self.delta[0],y+self.delta[1]),(w,h),0.,True,key=i,act=self.flash[i],drive=drive,progress=q,flip=flip,dims=(w,h),glyph=1)
    def scope(self):
        t=self.time
        self.layer("scope")
        for i,ch in enumerate('循环叠录'):
            k=bounce(t,14.292+i*.098,.672,.107)
            leave=curve(16.60+.056*i,17.09+.056*i,t)
            w=.438*k*(1.-leave)
            self.text(ch,(i-1.5)*.507,(-.245*(1-k)+leave*.29)*(-1)**i,w,ivory,opacity=step(.1,.55,k))
    def detail(self):
        t=self.time
        q=curve(17.56,18.912,t)
        k=curve(18.48,19.816,t)
        r=step(19.76,21.224,t)
        ang=tween((0.,0.,0.),(-26.,-24.,-11.),q)
        ang=tween(ang,(-30,9.,-8.),k)
        ang=tween(ang,(-59.,-24.,23.),r)
        focus=tween((-1.29,1.233,.509),(-1.12,1.18,.494),q)
        focus=tween(focus,(2.153,1.154,.619),k)
        focus=tween(focus,(2.394,1.227,.697),r)
        z=zoom(1.57,.613,q)
        z=zoom(z,1.011,k)
        z=zoom(z,1.327,r)
        self.stage(a=0.)
        self.machine(z,ang,(0,0),focus,14.8)
    def parade(self):
        t=self.time
        # an aligned procession of three finishes
        if t<22.39:
            q=curve(21.225,22.39,t)
            rot=tween((-59.,-24.,23.),(-23.,22.,-13.),q)
            focus=tween((2.394,1.227,.697),(0,0,.161),q)
            z=zoom(1.327,.221,q)
            self.stage(a=q)
            self.machine(z,rot,(0,0),focus,mix(14.8,23.,q))
            return
        u=curve(22.39,23.324,t)
        speed=3.*curve(22.61,25.41,t)
        pack=step(24.,25.418,t)
        closing=curve(25.42,26.606,t)
        spaced=2.94*(1.-u)+u*(1.338-.126*pack)+1.91*closing
        z=mix(.221,.156,u)
        z=mix(z,.134,pack)
        z=mix(z,.231,closing)
        theta=radians(-13.-2.*u+22.*pack-7.*closing)
        cs=cos(theta);sn=sin(theta)
        self.stage(0,-.835,1.12,1.-u+closing)
        for j in [0,-1,1]:
            for i in range(-3,7):
                centered=i-speed
                row=(centered+j*.5)*spaced
                col=j*(spaced*.716+1.245*pack)
                if abs(row)>2.8 or abs(col)>2.2:continue
                x=row*cs-col*sn
                y=row*sn+col*cs
                if j==0:y+=.118*pack*(1.-closing)*abs(centered)
                y-=.13*closing
                rxyz=(-23.+11.*u+6.*pack-7.*closing,22.-32.*u+15.*pack-15.*closing,-13.-2*u+22.*pack-7.*closing)
                if j==0:
                    rxyz=(rxyz[0],rxyz[1]+11.*centered*pack,rxyz[2]-8.*centered*pack-7.*pack*(1.-closing))
                self.machine(z*(1.+.112*pack*(1-closing)*max(0.,1-abs(centered))*(j==0)),rxyz,(x,y),(0,0,.161),23.,(i+j)%3)
    def outro(self):
        t=self.time
        a=step(26.606,28.28,t)
        m=curve(27.962,28.913,t)
        ang=tween((-13.,-10.,0.),(-20.,13.,-8.),a)
        ang=tween(ang,(-12.,-14.,-11.),m)
        z=mix(.231,.228,a)+.020*m
        cx=.63*m;cy=-.13+.026*sin((t-26.606)*2.276)+.141*m
        self.stage(cx,-.807,1.064,1.)
        self.machine(z,ang,(cx,cy),(0,0,.161),23.)
    def tagline(self):
        t=self.time
        for i,ch in enumerate('随手一拍自成一曲'):
            m=bounce(t,25.894+.061*i,.51,.076)
            k=curve(27.88+i*.026,28.52+i*.026,t)
            x=(i-3.5)*.231+(.072 if i>3 else -.072)
            self.text(ch,x,.74+.33*(1-m)+.38*k,.189*m,ink,h=(.028 if ch=='一' else .191)*m,opacity=(1-k)*step(.0,.5,m))
        if 26.39<t<28.57:
            self.text("，",-.013,.67,.053*step(26.39,26.58,t),red,opacity=step(28.43,28.13,t))
        if t>28.17:
            m=bounce(t,28.17,.753,.067)
            self.text('logo',-1.022,.097,.978*m,opacity=step(.05,.33,m))
            q=step(28.53,29.025,t)
            self.text('口袋鼓机',-1.029,-.224-(1.-q)*.093,.56,ink,'b',.21,opacity=q)
    def frame(self,t,dx=0.,dy=0.):
        self.time=t;self.delta=(dx,dy)
        self.fbo.use()
        self.fbo.clear(0.,0.,0.)
        self.dial=rotation(t)
        self.down,self.flash,self.amp=activity(t)
        if t<1.533:self.layer('start')
        elif t<6.289:self.hero()
        elif t<9.687:self.pads()
        elif t<14.046:
            if t<10.56:self.pads()
            else:self.fbo.clear(.105,.101,.098,1.)
            self.graphic()
        elif t<17.56:self.scope()
        elif t<21.225:self.detail()
        elif t<26.606:self.parade()
        else:self.outro()
        if t>25.894:self.tagline()
from math import radians

