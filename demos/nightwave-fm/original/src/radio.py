from common import *
import moderngl as gl
VERT="""#version 330
in vec2 pos;
void main(){gl_Position=vec4(pos,0,1);}
"""
FRAG="""#version 330
uniform vec2 center;
uniform float scale;
uniform float ss;
uniform float extension;
uniform mat3 view;
uniform float down;
uniform float turn;
uniform float on;
uniform float beat;
uniform float clock;
uniform float eve;
uniform sampler2D paint;
out vec4 color;
const float tau=6.283185307;
float sd(vec2 p,vec2 b,float r){
    vec2 q=abs(p)-b+r;
    return length(max(q,0.))+min(max(q.x,q.y),0.)-r;
}
float ex(float a,float b,float r){
    vec2 q=vec2(a,b)+r;
    return length(max(q,0.))+min(max(q.x,q.y),0.)-r;
}
float block(vec3 p,vec3 b,float r,float k){
    return ex(sd(p.xy,b.xy,r),abs(p.z)-b.z,k);
}
void add(inout vec2 id,float d,float m){if(d<id.x)id=vec2(d,m);}
const vec3 rod=vec3(-.525,-.851,0.);
const vec3 base=vec3(-82.,-66.,-17.);
float antenna(vec3 p,out float len){
    float h=clamp(dot(p-base,rod),0.,extension);
    len=h;
    float r=1.4+step(h,62.)*.6+step(h,15.)*.9+step(abs(h-61.),1.3)*.65;
    return min(length(p-base-h*rod)-r,length(p-base-extension*rod)-3.3);
}
vec2 model(vec3 p){
    vec2 id=vec2(block(p,vec3(108.,61.,30.),11.,4.),1.);
    float h;
    add(id,antenna(p,h),10.);
    add(id,length((p-base)*vec3(.94,1.,1.))-6.,10.);
    if (p.y < -45.){
        vec3 r=p.xzy;
        add(id,block(r-vec3(-82.,-17.,-61.),vec3(9.,9.,4.),8.,1.),2.);
        vec3 key=vec3(-61.,10.,-65.+down*6.);
        add(id,block(r-vec3(-61.,10.,-61.),vec3(17.6,10.,2.),5.,1.),2.);
        add(id,block(r-key,vec3(15.,7.6,6.),4.,1.6),4.);
        r.x-= -16.+clamp(round((r.x+16.)/20.),0.,1.)*20.;
        add(id,block(r-vec3(0.,10.,-62.),vec3(9.,8.,2.),3.,1.),2.);
        add(id,block(r-vec3(0.,10.,-64.),vec3(7.4,6.,4.),2.5,1.),11.);
    }
    if(p.y>39.){
        add(id,block(vec3(abs(p.x)-69.,p.z,p.y-61.),vec3(19.,20.,4.2),4.,1.8),2.);
    }
    if(p.z>6.){
        vec2 a=p.xy-vec2(-50.,0.);
        float r=length(a);
        add(id,ex(r-49.,abs(p.z-30.)-1.2,1.),5.);
        add(id,ex(r-47.,abs(p.z-30.)-2.8,1.5),2.);
        add(id,ex(r-44.,abs(p.z-30.)-3.9,1.),3.);
        vec2 b=vec2(49.,-24.);
        add(id,block(p-vec3(b,30.),vec3(47.,24.,2.),6.,1.4),2.);
        add(id,block(p-vec3(b,31.),vec3(44.7,21.7,1.9),4.3,.8),7.);
        vec2 k=p.xy-vec2(73.,28.);
        r=length(k);
        add(id,ex(r-21.,abs(p.z-30.)-2.5,1.),2.);
        add(id,ex(r-18.8,abs(p.z-34.)-6.,1.2),10.);
        add(id,ex(r-17.8,abs(p.z-36.)-8.,1.7),6.);
        vec3 b2=vec3(p.x-24.,p.y-36.,p.z);
        add(id,block(b2-vec3(0.,0.,31.),vec3(20.,7.,2.),6.,1.),2.);
        b2.x=abs(b2.x)-9.;
        add(id,block(b2-vec3(0.,0.,33.),vec3(8.,4.7,3.),4.,1.),11.);
    }
    if(p.x>85.){
        float r=length(p.yz-vec2(22.,2.));
        add(id,ex(r-6.,abs(p.x-108.)-1.8,.9),10.);
    }
    return id;
}
vec3 norm(vec3 p){
    vec2 e=vec2(.07,0.);
    return normalize(vec3(model(p+e.xyy).x-model(p-e.xyy).x,model(p+e.yxy).x-model(p-e.yxy).x,model(p+e.yyx).x-model(p-e.yyx).x));
}
vec3 quantize(vec3 c){return floor(c/3.+.5)*3.;}
void main(){
    vec2 pix=vec2(gl_FragCoord.x/ss,270.-gl_FragCoord.y/ss);
    vec2 xy=(pix-center)/scale;
    mat3 iv=transpose(view);
    vec3 eye=iv*vec3(xy,330.);
    vec3 dir=iv*vec3(0.,0.,-1.);
    float t=120.;
    float closest=200.;
    vec2 id;
    vec3 p;
    float eps=.04;
    for(int i=0;i<84;i++){
        p=eye+t*dir;
        id=model(p);
        closest=min(closest,id.x);
        if(id.x<eps||t>575.)break;
        t+=id.x*.88;
    }
    int m=int(id.y);
    if (id.x>=eps){
        color=(closest<max(.72,1.03/scale))?vec4(.08,.056,.15,1.):vec4(0.);
        return;
    }
    vec3 n=norm(p);
    vec3 N=view*n;
    vec3 l=normalize(vec3(-.55,-.83,.56));
    float lam=dot(N,l);
    float ndv=N.z;
    float s=dot(N,normalize(l+vec3(0.,0.,1.)));
    float glint=pow(max(0.,s),38.);
    float rim=max(0.,1.-ndv);
    float refl=dot(reflect(dir,n),vec3(.4,.8,.13));
    float grain=step(.5,fract((floor(pix.x)+floor(pix.y))*.5));
    float lamq=clamp(floor((lam+.04*grain)*5.+.55)/5.,-.7,1.);
    float ao=clamp(.43*model(p+n*4.5).x/4.5+.57*model(p+n*10.).x/10.,0.,1.);
    vec3 ink=vec3(26.,18.,42.);
    vec3 c;
    if(m==1){
        c=mix(vec3(174.,38.,41.),vec3(255.,109.,31.),clamp(lamq*1.15+.42,0.,1.));
        c+=vec3(40.,106.,42.)*max(0.,lamq-.40)*1.4;
        if(n.z>.99){
            c+=vec3(8.,26.,8.)*(.35-p.y/110.);
            c-=vec3(9.,9.,1.)*step(25.,p.y-p.x*.3+grain*1.2);
            c+=vec3(10.,17.,13.)*step(p.y-p.x*.2,-39.);
            vec4 tex=texture(paint,(p.xy+vec2(108.,61.))/vec2(216.,122.));
            c=mix(c,tex.rgb*255.,tex.a);
        }
        if(abs(p.z+6.)<1.1)c=vec3(85.,27.,48.);
        if(abs(p.z+3.9)<.85)c+=vec3(44.,29.,16.);
        if(p.z < -6.)c*=vec3(.87,.73,.96);
        if(n.x>.99){
            vec2 u=p.yz;
            if(abs(u.x+21.)<15.&&abs(u.y-8.)<9.){
                float g=mod(u.x+1.,5.);
                if(g<2.5)c=vec3(74.,27.,39.);
                else if(g<3.7)c+=vec3(62.,44.,13.);
            }
            if(abs(u.x-40.)<3.&&abs(u.y-4.)<7.)c=ink;
        }
        if(n.y<-.99){
            if(abs(p.x-56.)<31.&&abs(p.z-4.)<13.){
                float g=mod(p.x-2.,6.);
                if(g<3.)c=vec3(113.,38.,36.);
                else if(g<4.)c=vec3(255.,227.,126.);
            }
        }
        if(p.z>27.&&n.y<-.10)c+=vec3(85.,75.,41.);
        if(p.z>27.&&n.y>.20)c*=vec3(.80,.52,.63);
    }else if(m==2 || m==11){
        c=vec3(32.,23.,40.)+vec3(38.,36.,47.)*lamq;
        if(m==11){
            c+=vec3(20.,24.,27.);
            if(p.y>0.&&p.z>35.95&&abs(p.y-36.)<.9&&abs(abs(p.x-24.)-9.)<3.7)c=vec3(249.,202.,116.);
            if(p.y>0.&&p.z>35.95&&abs(p.x-33.)<.85&&abs(p.y-36.)<3.6)c=vec3(249.,202.,116.);
        }
        if(n.y<-.5)c+=vec3(51.,52.,55.);
    }else if(m==3){
        vec2 a=p.xy-vec2(-50.,0.);
        float r=length(a);
        c=vec3(41.,37.,55.)+vec3(19.,23.,24.)*lamq;
        float cone=length(a+vec2(4.,3.));
        c+=vec3(14.,11.,12.)*step(26.,cone)*step(cone,33.);
        c-=vec3(7.,12.,9.)*step(12.,cone)*step(cone,23.);
        c+=vec3(17.,18.,22.)*step(a.y+a.x*.53,-15.);
        float grid=3.65;
        vec2 b=a;
        b.x+=grid*.5*mod(floor(b.y/grid+.5),2.);
        vec2 uv=mod(b+grid*.5,grid)-grid*.5;
        if(r<42.&&length(uv)<1.48)c=length(uv+vec2(0.,.37))<1.39?vec3(15.,14.,29.):vec3(113.,99.,97.);
        if(r>42.&&r<43.1)c=vec3(21.,17.,29.);
        if(r<41.&&length(uv)<1.&&beat>.05)c+=vec3(35.,17.,7.)*beat*max(0.,1.-abs(r-35.*beat)/10.);
    }else if(m==5){
        c=vec3(226.,129.,65.)+vec3(53.,89.,75.)*lamq;
    }else if(m==4 || m==6){
        c=vec3(219.,165.,101.)+vec3(72.,89.,91.)*lamq;
        if(m==6){
            vec2 u=p.xy-vec2(73.,28.);
            float r=length(u);
            vec2 h=vec2(sin(turn),-cos(turn));
            if(r>16.&&cos((atan(u.x,u.y)+turn)*36.)<-.04)c-=vec3(39.,33.,31.);
            if(p.z>43.8 && abs(dot(u,vec2(-h.y,h.x)))<1.6&&dot(u,h)>7.&&r<16.)c=vec3(77.,38.,38.);
            if(p.z>43.8 && r<13.4)c+=vec3(22.,22.,22.);
            if(p.z>43.8 && r>13.&&r<14.)c-=vec3(20.,25.,17.);
        }else if(n.y<-.99){
            vec2 v=p.xz-vec2(-61.,10.);
            if((abs(length(v)-4.)<.9&&(abs(v.x)>2.||v.y>0.))||(abs(v.x)<.85&&v.y<0.&&v.y>-5.))c=vec3(155.,69.,34.);
        }
    }else if(m==7){
        vec2 uv=(p.xy+vec2(108.,61.))/vec2(216.,122.);
        c=texture(paint,uv).rgb*255.;
        float g=p.x+.53*p.y+N.x*31.;
        if((g<15.&&g>1.)||(g<22.&&g>18.)||(g>64.&&g<75.))c+=vec3(13.,16.,18.);
        if(n.z<.8)c*=.45;
        if(p.y<-43.)c+=vec3(32.,37.,38.);
    }else{
        c=vec3(62.,47.,67.);
        if(refl<.3)c=vec3(173.,159.,158.);
        if(refl<-.26)c=vec3(71.,67.,99.);
        if(refl<-.68)c=vec3(247.,233.,195.);
        if(abs(refl-.11)<.12)c=vec3(255.,247.,219.);
        if(p.x>108.&&length(p.yz-vec2(22.,2.))<4.)c=ink;
    }
    if(m!=7)c*=mix(vec3(.48,.35,.52),vec3(1.),clamp(ao*1.32-.27,0.,1.));
    if(m!=3){
        c+=glint*vec3(127.,124.,84.);
        if(ndv<.36&&N.y<.24)c+=vec3(26.,77.,102.)*eve;
        if(ndv<.18&&m!=10)c=mix(c,ink,.57);
        if(ndv<.59&&lam>.28)c+=vec3(98.,83.,53.);
        if(N.x>.7)c+=vec3(16.,35.,74.)*eve;
    }
    c=mix(c,c*vec3(.87,.83,1.)+vec3(7.,1.,14.),eve*.60);
    color=vec4(quantize(c)/255.,1.);
}
"""
def texscreen(freq,on,t,amp):
    # Hand-pixelled enamel markings and illuminated FM glass
    p=canvas(432,244);d=ImageDraw.Draw(p)
    ink='6f2d2d'
    d.rounded_rectangle((221,29,407,118),10,fill=col('172032'))
    v=mix('293540','143342',on)
    d.rounded_rectangle((223,31,406,117),8,fill=col(v))
    lit=mix('3c4851','86ffe9',on)
    hot=mix('34404b','fff9c9',on)
    for x in range(235,399,5):
        h=9 if (x-235)%20==0 else 5
        box(d,x,41,2,h,mix('364453','68c6b7',on))
    box(d,235,54,162,1,mix('374657','519487',on))
    box(d,round(237+154*(freq-76)/32),38,4,19,mix('34414d','ff7649',on))
    label(d,235,65,'FM',lit,2,2)
    label(d,368,91,'MHZ',lit,1,1)
    s=f'{freq:04.1f}'
    xx=362-len(s)*23
    if '.' in s:xx+=13
    for ch in s:
        if ch=='.':box(d,xx-1,93,6,6,hot);xx+=10;continue
        for j,chv in enumerate(['abcdef','bc','abged','abgcd','fgbc','afgcd','afgecd','abc','abcdefg','abcfgd'][int(ch)]):
            u={'a':(1,0,16,5),'b':(14,2,5,15),'c':(14,19,5,15),'d':(1,31,16,5),'e':(0,19,5,15),'f':(0,2,5,15),'g':(2,15,15,5)}[chv]
            box(d,xx+u[0],63+u[1],u[2],u[3],hot)
        xx+=23
    for i in range(6):
        h=round(3+on*(5+6*sin(19*t+13*i)+7*amp))
        box(d,235+i*4,99-h,3,h,lit)
    for i in range(4):box(d,372+i*6,82-5*i,4,5+5*i,lit if on>.3 else '35424a')
    for i in range(7):
        u=(i-3)*.33
        x,y=362+47*sin(u),178-47*cos(u)
        path(d,[(x,y),(x+sin(u)*4,y-cos(u)*4)],ink,2)
    label(d,225,150,'NW-1','70212a',2,2)
    for i,h in enumerate((6,13,22,13,6)):box(d,278+i*6,157-h//2,4,h,'80232a')
    dot(d,200,214,ink,6);dot(d,200,214,mix('561f23','b2ffee',on),4)
    for x in (18,414):
        for y in (18,226):
            dot(d,x,y,'ffa94d',4);dot(d,x,y-1,'92312b',4);path(d,[(x-2,y+1),(x+2,y-3)],'471928',2)
    return p
def matrix(yaw,pitch,roll):
    a,b,c=map(radians,(yaw,pitch,roll))
    return np.array([[cos(c),-sin(c),0],[sin(c),cos(c),0],[0,0,1]])@np.array([[1,0,0],[0,cos(b),sin(b)],[0,-sin(b),cos(b)]])@np.array([[cos(a),0,-sin(a)],[0,1,0],[sin(a),0,cos(a)]])
class Radio:
    def __init__(self):
        ctx=self.ctx=gl.create_standalone_context()
        self.pr=ctx.program(vertex_shader=VERT,fragment_shader=FRAG)
        buf=ctx.buffer(np.array([-1,-1,-1,3,3,-1],dtype='f4').tobytes())
        self.va=ctx.vertex_array(self.pr,[(buf,'2f','pos')])
        self.fb=ctx.simple_framebuffer((W*3,H*3),components=4)
        self.tex=ctx.texture((432,244),4)
        self.tex.filter=(gl.NEAREST,gl.NEAREST)
    def render(self,t,x=240,y=135,scale=1,yaw=18,pitch=10,roll=0,down=0,on=1,freq=88.8,turn=1,beat=0,eve=.4,extension=114):
        v=matrix(yaw,pitch,roll)
        self.fb.use();self.fb.clear()
        self.tex.write(texscreen(freq,on,t,beat).tobytes());self.tex.use()
        self.pr['view'].write(v.T.astype('f4').tobytes())
        for k,q in {'center':(x,y),'scale':scale,'extension':extension,'ss':3.,'beat':beat,'down':down,'on':on,'clock':t,'turn':turn,'eve':eve,'paint':0}.items():
            if k in self.pr:self.pr[k].value=q
        self.va.render()
        self.pos=lambda pt:tuple((v@pt)[:2]*scale+[x,y])
        pixels=np.frombuffer(self.fb.read(components=4,alignment=1),dtype=np.uint8).reshape(H*3,W*3,4)
        s=cv2.resize(pixels,(W,H),interpolation=cv2.INTER_AREA)
        # retain the crisp centre sample while reducing subpixel sparkle in mesh
        a=cv2.addWeighted(s,.81,pixels[1::3,1::3],.19,0)
        a[:,:,3]=np.where(s[:,:,3]>=110,255,0)
        return Image.fromarray(a[::-1])
@lru_cache(None)
def getradio():return Radio()
def radio(im,*args,**kw):
    r=getradio()
    a=r.render(*args,**kw)
    blit(im,a)
    return r.pos
if __name__=='__main__':
    for i,(x,y,scale,ya,pi1,ro) in enumerate([(215,166,1.32,24,13,-4),(172,158,1.06,13,9,0),(100,203,3.35,-12,3,-7)]):
        im=gradient([(0,'21174b'),(270,'d45d7c')])
        radio(im,2,x,y,scale,ya,pi1,ro)
        save_test(finish(im),'radio'+str(i))

