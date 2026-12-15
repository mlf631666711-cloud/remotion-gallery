"""Offscreen GPU press. Stage coordinates in 1080p. All angles clockwise, all times absolute."""
from pathlib import Path
import os,sys,subprocess,math,time,random
from functools import lru_cache
from math import sin,cos,pi,radians
from PIL import Image,ImageColor
import numpy as np,moderngl as gl,cv2
from take import *
ROOT=Path(__file__).resolve().parent
os.chdir(ROOT)
cv2.setNumThreads(2)
M=gl.create_standalone_context(require=330)
VS="""
#version 330
in vec2 p;
uniform vec4 box;
uniform vec2 basis;
out vec2 uv;out vec2 px;
void main(){
   uv=(p+1.)*.5;
   vec2 q=p*box.zw*.5;
   px=box.xy+vec2(q.x*basis.x-q.y*basis.y,q.x*basis.y+q.y*basis.x);
   gl_Position=vec4(px.x/960.-1.,1.-px.y/540.,0.,1.);
}"""
FS="""
#version 330
uniform sampler2D img;uniform sampler2D tooth;
uniform int mode;
uniform vec4 col;uniform vec4 rect;uniform vec4 par;
uniform vec4 crop;
uniform vec2 jit;
in vec2 uv;in vec2 px;
out vec4 frag;
const float tau=6.2831853;
float sat(float a){return clamp(a,0.,1.);}
void main(){
    vec2 d=uv*2.-1.;float r=length(d);
    if(px.x<crop.x || px.y<crop.y || px.x>crop.z || px.y>crop.w)discard;
    vec4 c=col;
    if(mode==1 || mode==2 || mode==7){
        vec2 st=rect.xy+uv*rect.zw;
        vec4 tx=texture(img,st);
        if(mode==1)c.rgb=tx.rgb;
        if(mode==7){
            float v=dot(tx.rgb,vec3(.30,.56,.14));
            vec2 dd=fract(mat2(.87,.5,-.5,.87)*px/par.x)-.5;
            c.rgb=mix(c.rgb,vec3(1.,.965,.881),smoothstep(.37,.63,v*1.22+length(dd)-.37));
        }
        c.a*=tx.a;
    }
    if(mode==3){ // amplitude modulated 30° screen
        vec2 v=mat2(.866,.5,-.5,.866)*px/par.x;
        float dist=length(fract(v)-.5);
        float rad=par.y+par.z*(1.-r);
        c.a*=1.-smoothstep(rad-.68/par.x,rad+.68/par.x,dist);
    }
    if(mode==4){ // rays
        float angle=atan(d.y,d.x);
        float t=angle*par.x/tau+par.y+par.w*r;
        float pp=fract(t);
        float thick=par.z*(.86+.092*cos(floor(t)*21.47)+.125*sin(floor(t)*11.57));
        float edge=fwidth(t)*.51+.0001;
        c.a*=1.-smoothstep(thick-edge,thick+edge,abs(pp-.5));
        c.a*=smoothstep(.033,.043,r);
    }
    if(mode==5){ // solid circle / ring
        float edge=.0001+fwidth(r)*.6;
        c.a*=(1.-smoothstep(1.-edge*2.,1.,r))*smoothstep(par.x-edge,par.x+edge,r);
    }
    if(mode==6){ // iridescent carbonation bubbles
        if(r>=1.)discard;
        float h=sqrt(max(1.-r*r,0.));
        vec3 n=vec3(d,h);float k=pow(1.-h,1.4);
        float a=dot(n,normalize(vec3(-.45,-.61,.64)));
        float b=dot(n,normalize(vec3(.62,.65,.41)));
        float l=dot(n,normalize(vec3(-.31,-.54,.78)));
        float caustic=sin(dot(d,vec2(.8,.89))*7.+.35)*.5+.5;
        float spec=pow(sat(a),141.)+pow(sat(l),269.)*.63+pow(sat(b),21.)*.69;
        float lit=pow(.5+.5*sin(atan(d.y,d.x)*2.+.6),6.)*smoothstep(.60,.93,r);
        float lr=smoothstep(.77,.89,r)*(1.-smoothstep(.89,.993,r));
        c.rgb=mix(vec3(.14,.035,.27),col.rgb,saturate(0.22+caustic*.7));
        c.rgb=mix(c.rgb,vec3(1.),sat(k*1.54+spec*2.8+lit+lr*.27));
        c.a*=sat(.116+k*1.2+spec*2.75+lit*.81+lr*.14)*smoothstep(0.,fwidth(r)*1.1,1.-r);
    }
    if(mode==12){
        if(r>1.)discard;
        float q=atan(d.y,d.x)+par.x;
        float arc=abs(cos(q*1.71+sin(q*.5)));
        float shine=pow(max(0.,.5+.5*cos(2.*q)),3.);
        float ring=smoothstep(.5,.89,r)*(.5+.5*cos(r*par.y));
        c.rgb=mix(col.rgb,vec3(.32,.24,.42),ring*.2+shine*.39);
        if(r>.93)c.rgb=mix(vec3(.08,.06,.14),vec3(.89,.87,.80),step(.35,cos(q*154.))*step(r,.981));
        if(r<.46)c.rgb=mix(vec3(1.,.368,.037),vec3(.965,1.,.028),step(.4,cos(q*15.)));
        if(abs(r-.469)<.009)c.rgb=vec3(.99,.964,.89);
        c.a*=1.-smoothstep(.991,.999,r);
    }
    if(mode==13){
        if(r>=1.)discard;
        c.a*=pow(1.-r*r,2.3);
    }
    if(mode==8){ // overscanned print. Luminance grain on the photographic layer is kept fine.
        vec3 t=texture(tooth,(px+jit)/2048.).rgb;
        vec2 a=rect.xy+uv*rect.zw+vec2(t.g-.5,t.r-.5)*vec2(.00085,.00149);
        vec2 off=vec2(1.55/1920.,-.69/1080.)*par.y;
        vec3 ref=texture(img,a).rgb;
        vec3 v=vec3(texture(img,a+off).r,ref.g,texture(img,a-off).b);
        vec3 p=mix(ref,v,.46);
        float glare=max(0.,t.r-.825)*max(0.,t.g-.33);
        float dotp=max(0.,.163-t.r)*max(0.,.585-t.g);
        float noise=(t.r-.5)*.167+(t.g-.5)*.119+(t.b-.5)*.45;
        p+=noise*(.54+.46*sin(3.14159*p.g))+.68*glare-.78*dotp;
        p=clamp(p,.0,1.);
        c=vec4(p,1.);
    }
    if(mode==9){ // two-zone checker screen
        c.a*=mod(floor(uv.x*par.x)+floor(uv.y*par.y),2.);
    }
    if(mode==10 || mode==11){ // peeled diagonal mask
        float x=(par.z>0.5 ? 1920.-px.x:px.x)+(px.y-540.)*par.y;
        float rag=texture(tooth,vec2(px.y/2100.,.47)).r*11.+texture(tooth,vec2(px.y/5700.,.39)).g*65.;
        float diff=x-par.x+rag+31.*sin(px.y*.021)+15.*sin(px.y*.047);
        if(diff>0.)discard;
        if(mode==11)c.rgb=texture(img,vec2(uv.x,1.-uv.y)).rgb;
        if(diff>-22.)c.rgb=vec3(1.,.967,.89);
    }
    if(c.a<=.003)discard;
    frag=c;
}""".replace('saturate(','sat(')
prog=M.program(vertex_shader=VS,fragment_shader=FS)
quad=M.vertex_array(prog,[(M.buffer(np.array([-1,-1,1,-1,-1,1,1,1],dtype='f').tobytes()),'2f','p')])
prog['img']=0;prog['tooth']=1
def upload(p):
    arr=cv2.imread(str(p),cv2.IMREAD_UNCHANGED)
    if arr is None:raise IOError(str(p))
    h,w,n=arr.shape; tx=M.texture((w,h),n,arr.tobytes(),alignment=1)
    tx.swizzle='BGRA' if n==4 else 'BGR1'
    tx.repeat_x=tx.repeat_y=False;tx.build_mipmaps();tx.filter=(gl.LINEAR_MIPMAP_LINEAR,gl.LINEAR)
    return tx
@lru_cache(maxsize=135)
def tex(s):return upload(ROOT/'art'/(s+'.png'))
@lru_cache(maxsize=256)
def rgb(s):return tuple(x/255. for x in ImageColor.getrgb(s))
W='#fff7df';Y='#efff0a';V='#6621fa';O='#ff610d';K='#160f20';P='#b699ff'
D='#371079';MEL='#ff972c'
atlas={'slice':(3,3,609,620),'wedge':(635,15,616,601),'mouth':(3,626,585,626),'box':(603,713,649,488)}
tooth=tex('tooth');tooth.repeat_x=tooth.repeat_y=True;tooth.use(1)
def init(width):
    global screen,base,w,h,under
    w=width;h=round(width*9/16)
    base=M.framebuffer([M.texture((w,h),3)])
    under=M.framebuffer([M.texture((w,h),3)])
    screen=M.framebuffer([M.texture((w,h),3)])
    M.blend_func=(gl.SRC_ALPHA,gl.ONE_MINUS_SRC_ALPHA)
clipall=(-2000,-2000,4000,4000)
def draw(kind,x,y,width,height,a=0,c=W,op=1.,par=(0.,0.,0.,0.),rect=(0.,0.,1.,1.),clip=clipall):
    if min(abs(width),abs(height))<.2 or op<=.001:return
    prog['box'].value=(x,y,width,height);ang=radians(a)
    prog['basis'].value=(cos(ang),sin(ang))
    prog['col'].value=(*rgb(c),op);prog['mode'].value=kind
    prog['rect'].value=rect;prog['par'].value=par;prog['crop'].value=clip
    quad.render(gl.TRIANGLE_STRIP)
def begin(frame,c):
    global current,plates,wipe
    wipe=None
    current=frame;plates={}
    base.use();base.clear(*rgb(c),1);M.enable(gl.BLEND)
    tex('shine').use(0)
def end(offset=1):
    if wipe is not None:ink_under()
    M.disable(gl.BLEND)
    screen.use();a=base.color_attachments[0];a.repeat_x=a.repeat_y=False;a.use(0)
    prog['jit'].value=((current//5%3)*41,(current//5%4)*71)
    draw(8,960,540,1920,1080,par=(current,offset,0,0),rect=(0,1,1,-1))
    data=screen.read(components=3,alignment=1)
    for tx in plates.values():tx.release()
    return np.frombuffer(data,dtype='uint8').reshape(h,w,3)[::-1].copy()
def paint(name,x,y,wid,ht=None,a=0,c=None,op=1.,shadow=None,riso=False,clip=clipall):
    if abs(wid)<1 or op<=.001:return
    rect=(0.,0.,1.,1.)
    if isinstance(name,str):
        if name in atlas:
            tx=tex('scraps');qx,qy,ww,hh=atlas[name];rect=(qx/1254,qy/1254,ww/1254,hh/1254)
        else:tx=tex(name);ww,hh=tx.size
    else:tx=name;ww,hh=tx.size
    if ht is None:ht=abs(wid)*hh/ww
    if abs(ht)<1:return
    tx.use(0)
    if shadow:
        offsetx,offsety,co=shadow
        draw(2,x+offsetx,y+offsety,wid,ht,a,co,op,rect=rect,clip=clip)
    draw(7 if riso else (1 if c is None else 2),x,y,wid,ht,a,c or W,op,par=(8.,0.,0.,0.),rect=rect,clip=clip)
def rect(x,y,w,h,c,a=0,op=1.):draw(0,x,y,w,h,a,c,op)
def dot(x,y,sz,c,ring=0.,op=1.):draw(5,x,y,sz,sz,0,c,op,(ring,0.,0.,0.))
def dots(x,y,sz,c,dx=13,rate=.54,op=1.,a=0):draw(3,x,y,sz,sz,a,c,op,(dx,-.052,rate,0.))
def rays(x,y,c,t,n=27,wide=.16,spin=.0,op=1.):draw(4,x,y,4820,4820,t,c,op,(n,.0,wide,spin))
def bubble(x,y,sz,rot=0,c=P,op=1.):draw(6,x,y,sz,sz,rot,c,op)
def peel(x,col,slant=.4):draw(10,960,540,1920,1080,0,col,1.,(x,slant,0.,0.))
def bar(x,y,angle,color=K,ink=W,wid=2400,ht=125,shift=0):
    rect(x,y,wid,ht,color,angle)
    paint('type5',x-shift*cos(radians(angle)),y-shift*sin(radians(angle)),wid*1.39,ht*.52,angle,ink)
def rip(x,y,wid,ht,a,c,j=0,e=19):
    paint('tear'+str(j%4),x,y,wid,ht+2*e,a,W,shadow=(6,8,K))
    paint('tear'+str(j%4),x,y,wid,ht,a,c)
def tape(x,y,wid,angle,z=0):paint('checker' if z else 'tape',x,y,wid,a=angle)
def cross(x,y,c=K,wid=44):paint('cross',x,y,wid,c=c)
def sparkle(x,y,sz,ang=0,c=W):paint('shine',x,y,sz,a=ang,c=c)
def plate(shot,num):
    count={'jet':57,'glass':45}.get(shot,counts.get(shot))
    name=shot+'%03d'%min(count-1,max(0,int(round(num))))
    if name not in plates:
        file=ROOT/'plates'/(name+'.png')
        if not file.exists() and shot in ('open','macro','lime','zero','click','pop','trio','flash','final'):file=ROOT.parent/'plates'/(name+'.png')
        if not file.exists():
            if not PREVIEW:raise FileNotFoundError(file)
            fallbacks.add(shot)
            file=ROOT/'plates'/('open000.png' if shot=='click' else 'open095.png')
        plates[name]=upload(file)
    return plates[name]
def can(shot,num,x,y,wid,ang,shadow=K,offset=(-24,18),outline=0):
    tx=plate(shot,num)
    if shadow:paint(tx,x+offset[0],y+offset[1],wid,a=ang,c=shadow)
    if outline:
        for j in range(8):paint(tx,x+outline*cos(j*pi/4),y+outline*sin(j*pi/4),wid,a=ang,c=W)
    paint(tx,x,y,wid,a=ang)
    return tx
def seg(t,a,b):return clamp((t-a)/(b-a))
def smack(t,d=.18):
    if t<0:return 0
    x=clamp(t/d)
    return 1+2.702*(x-1)**3+1.702*(x-1)**2
def kick(t,d=.114):return (1-clamp((t%.5)/d))**2
def chop(t):return math.floor(t*12)/12
def wig(t):return sin(chop(t)*17)*2.3
def twinkle(t,pts,col=W):
    for i,(x,y,sz) in enumerate(pts):sparkle(x,y,sz*(.73+.25*sin(t*12+i*3.14)+.3*kick(t)),22*sin(t*5+i*7),col)
def transition(t,speed,col,ang=.4):
    global wipe
    x=-358+3240*clamp(t/(speed-.016))**1.42
    turn=1 if current//60 in [3,8,13,19,23,25] else 0
    for off,c in [(0,col),(-206,K),(-310,Y)]:
        draw(10,960,540,1920,1080,0,c,1.,(x+off,ang,turn,0.))
    if x>182:wipe=(x-417,ang,turn)
def ink_under():
    global base,current,plates,wipe
    from edit import revolve,flavour,zero,pour,soundbox,endcard,yell,group,deckshow,slogan,serve,detail
    routes={240:revolve,420:detail,540:flavour,630:zero,840:pour,960:serve,1080:yell,1140:slogan,1200:soundbox,1440:group,1560:deckshow,1650:endcard}
    fc=next(s for s in routes if s>current)
    fun=routes[fc]
    kept=base,current,plates,wipe
    base=under
    fun(fc,0.)
    for tx in plates.values():tx.release()
    base,current,plates,wipe=kept
    base.use()
    under.color_attachments[0].use(0)
    draw(11,960,540,1920,1080,0,W,1.,(*wipe,0.))
PREVIEW=False
fallbacks=set()
