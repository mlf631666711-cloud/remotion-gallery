#version 430
in vec3 loc,wnorm,lnorm,eye;
in vec2 uv;
flat in int id,idx;
uniform sampler2D silk;
uniform float t, spinLight,blink;
uniform int variant;
uniform float hit[8];
uniform float pulse;
out vec4 frag;
const vec3 lime=vec3(.82,1.,.25);
const vec3 orange=vec3(1.,.294,.061);
float sat(float a){return clamp(a,0.,1.);}
float sq(float a){return a*a;}
float hash(vec2 p){
    vec3 p3=fract(p.xyx*vec3(.1031,.11369,.13787));
    p3+=dot(p3,p3.yzx+19.19);
    return fract((p3.x+p3.y)*p3.z);
}
float gauss(float v,float r){return exp2(-sq(v/r));}
float rr(vec2 p,vec2 b,float r){
    vec2 d=abs(p)-b+r;return min(max(d.x,d.y),0.)+length(max(d,0.))-r;
}
float rectlamp(vec3 R,vec3 d,vec2 w,float blur){
    d=normalize(d);
    vec3 tx=normalize(cross(d,vec3(0,1.,0)));
    vec2 q=abs(vec2(dot(R,tx),dot(R,cross(tx,d))));
    vec2 m=smoothstep(w+blur,w-blur,q);
    return m.x*m.y*smoothstep(0.,.25,dot(R,d));
}
float matrixface(vec2 v,float time){
    float bounce=sin(time*6.283)*.55+pulse*.94;
    vec2 e=vec2(abs(v.x)-8.,v.y-4.-bounce);
    float f=rr(e,vec2(2.,mix(4.,.65,blink)),1.05);
    vec2 m=v-vec2(0,3.+bounce*.45);
    float smile=max(abs(length(m)-(12.6-.7*pulse))-1.32,m.y+6.9);
    float res=min(f,smile);
    for(int i=0;i<7;i++){
        float x=float(i);
        vec2 b=vec2(abs(v.x)-23.-x*2.93,v.y);
        float amp=1.6+pow(max(0.,sin(x*.81-time*7.+.65)),2.)*6.+(1.+sin(2.*x+time*11.))*1.6+pulse*3.;
        res=min(res,rr(b,vec2(.81,amp*(1.-.071*x)),.6));
    }
    return 1.-smoothstep(-.21,.5,res);
}
vec3 display(vec2 coord,float time){
    vec2 size=vec2(94.,38.);
    vec2 gr=coord*size;
    vec2 c=floor(gr)-.5*size+.5;
    float fv=matrixface(c,time);
    float x=c.x;
    float val=sin(x*.183-time*7.)*6.+sin(x*.39+time*4.)*2.3;
    float amp=(3.7+pulse*6.)*(.52+.41*sin(x*.245+time*7.1))+(3.+1.9*sin(x*.51-time*9.));
    float wave=(1.-smoothstep(amp-.5,amp+.5,abs(c.y-val*.6)))*step(.51,mod(c.x+.1,2.));
    float st=step(.28,fract((x+44.)/5.5))*step(abs(c.x),44.)*step(abs(c.y+15.),.8);
    wave=max(wave,st*(.16+.84*step(abs(floor((x+44.)/5.5)-mod(floor(time*8.),16.)),.15)));
    float f=mix(fv,wave,smoothstep(5.7,6.1,time)-smoothstep(25.,25.55,time));
    float fill=1.-smoothstep(.295,.51,length(fract(gr)-.5));
    fill=mix(fill,.65,smoothstep(.32,1.,fwidth(gr.x)));
    vec3 col=variant==1?vec3(1.,.39,.085):lime;
    if(variant==2)col=vec3(1.,.962,.815);
    return (f*(fill*.93+.19)+fill*.032)*col;
}
void main(){
    vec3 n=normalize(wnorm),ln=normalize(lnorm),v=normalize(eye);
    vec3 refl=reflect(-v,n);
    vec3 L=normalize(vec3(-.56+.28*sin(spinLight),.84,.89));
    float diffuse=dot(n,L);
    float fres=pow(1.-max(dot(v,n),0.),4.);
    vec3 key=vec3(1.,.97,.91);
    vec3 c=vec3(.124,.122,.125);
    vec3 body=variant==0?vec3(.923,.909,.866):variant==1?vec3(.228,.228,.232):vec3(1.,.337,.09);
    float spec=.134,rough=.23,ao=1.,grain=.018;
    vec3 glow=vec3(0);
    vec2 at=loc.xy;
    bool lettering=false;
    float gt=0.;
    if(id==1||id==2){
        c=body;
        if(id==2){c*=.88;ao=.93;}
        if(id==1 && ln.z>.3){
            vec2 p=loc.xy;
            float dial=length(p-vec2(2.394,1.224))-.822;
            float bezel=rr(p-vec2(-1.29,1.233),vec2(2.026,.922),.288);
            vec2 pp=vec2(mod(p.x+3.28,1.64)-.82,abs(p.y+1.15)-.57);
            pp.x=abs(abs(p.x)-1.64)-.82;
            float pad=rr(pp,vec2(.77,.507),.212);
            float ao1=min(min(pad,bezel),dial);
            ao*=1.-.50*exp(-max(0.,ao1)*50.);
            ao*=1.-.12*exp(-max(0.,min(pad,dial)) *9.);
            float dir=length(p-vec2(2.52,1.065))-.765;
            ao*=1.-.54*smoothstep(.245,-.145,dir);
            vec2 coord=vec2(abs(abs(p.x-.056)-1.64)-.82,abs(p.y+1.21)-.57);
            ao*=1.-.285*smoothstep(.12,-.07,rr(coord,vec2(.766,.492),.199));
            float ports=rr(vec2((p.x-1.124),max(abs(p.y-1.233)-.605,abs(mod(p.y-1.233,.173)-.0865))),vec2(.223,.045),.044);
            ao*=1.-.28*exp(-max(0.,ports)*70.);
            lettering=true;
        }
        if(id==1 && ln.y<-.93){
            at=vec2(loc.x,loc.z-3.22);
            lettering=true;
        }
    }
    if(id==3){c=vec3(.147,.146,.157);spec=.14;}
    if(id==4 || id==19){c=id==4?vec3(.44,.42,.41):vec3(.115,.113,.106);spec=.43;rough=.085;grain=.01;}
    if(id==5||id==6){
        c=vec3(.064,.066,.066);spec=.215;rough=.034;grain=.002;
        if(id==6){
            c=vec3(.074,.082,.079);
            glow=display(uv,t);
        }
        float sweep=mod(t*.32+.1,2.2)-.45;
        float bar=(loc.x+3.3)/4.+(loc.y-1.)*.13;
        gt=.104*smoothstep(.32,.0,abs(sweep-bar))*smoothstep(-.009,.009,sweep-bar);
        gt+=.065*smoothstep(.52,0.,bar+.04);
        gt*=1.-smoothstep(17.1,17.51,t)*smoothstep(18.5,17.6,t);
    }
    if(id==7||id==18){c=id==7?vec3(.114,.107,.097):vec3(.076,.072,.066);spec=.063;ao=.84;}
    if(id==9||id==10){
        c=variant==2?vec3(.132,.134,.132):orange;
        float rad=length(loc.xy-vec2(2.394,1.224));
        if(id==9){
            ao=.83+.17*smoothstep(.53,.83,loc.z);spec=.175;rough=.183;
        }else{
            spec=.18;rough=.32;
            c+=.007*cos(rad*332.);
        }
    }
    if(id==11){c=variant==2?vec3(.93,.92,.85):vec3(.112,.103,.09);spec=.062;grain=.004;}
    if(id==12||id==13||id==15){
        float h=hit[idx-1];
        bool dark=(idx==4);
        vec3 led=idx==8?lime:(idx==4?lime:vec3(1.,.30,.028));
        c=idx==8?(variant==2?vec3(.167):orange):dark?vec3(.20,.194,.19):(variant==1?vec3(.365,.365,.37):variant==2?vec3(1.,.695,.453):vec3(.994,.988,.958));
        if(id==12){
            spec=.076;rough=.31;
            ao=.41+.59*smoothstep(.428,.599,loc.z);
            lettering=ln.z>.5;
            float edge=1.-smoothstep(.46,.50,max(abs(uv.x-.5),abs(uv.y-.5)));
            glow=h*led*(.065+.27*(1.-edge));
            c=mix(c,led,h*(idx==8?.14:.33));
        }else if(id==13){
            c=vec3(.31,.29,.28);
            glow=h*led*1.44;spec=.09;grain=.003;
        }else{
            c=vec3(.095,.077,.057);
            glow=led*h*1.37;spec=.04;grain=.003;
        }
    }
    if(id==14){
        float s=mod(floor(t*8.),8.);
        c=vec3(.26,.253,.236);spec=.08;
        glow=(variant==2?lime:orange)*((idx-10)==int(s)?1.35:(idx-10)<s?.36:.0);
    }
    if(id==17){c=vec3(.029,.026,.024);spec=.022;}
    if(lettering){
        vec4 mark=texture(silk,vec2(at.x,-at.y)/8.+.5);
        if(variant==1&&mark.r<.35)mark.rgb=vec3(.96,.94,.91);
        if(variant==2&&mark.g<.32&&mark.r>.92)mark.rgb=vec3(.99,.96,.89);
        c=mix(c,mark.rgb,mark.a);
        spec*=1.-mark.a*.35;
        glow*=1.-mark.a;
    }
    float noise=hash(floor((loc.xy+loc.z*vec2(.81,.64))*456.))-.5;
    c+=noise*grain*1.46;
    float ndv=max(dot(n,v),.0);
    float b=rough;
    float strip=rectlamp(refl,vec3(-.84,.44+sin(spinLight)*.32,.55),vec2(.373,.56),b);
    float side=rectlamp(refl,vec3(.85,.42,-.66),vec2(.234,.75),b);
    float top=rectlamp(refl,vec3(.05,1.,-.52),vec2(.91,.21),b);
    float low=rectlamp(refl,vec3(.67,-.53,.23),vec2(.36,.22),b);
    vec3 shine=spec*(strip*vec3(1.22,1.2,1.13)+side*vec3(1.,1.09,1.18)*1.7+top*1.35+low*.53);
    shine+=vec3(.15,.16,.17)*fres*(.72+max(0.,n.y)*1.5);
    float ndl=max(.0,diffuse);
    vec3 env=mix(vec3(.56,.53,.495),vec3(.705,.728,.755),.5+n.y*.5);
    env-=.063*(1.-n.z);
    vec3 color=c*ao*(env+.407*key*ndl+.053*max(0.,dot(n,vec3(.95,.31,.2))))+shine*ao+glow+gt;
    vec3 hi=max(color-.84,0.);color=min(color,vec3(.84))+.193*(1.-exp(-hi*5.3));
    // Rotary feedback expands in the surface plane as the encoder turns
    if(t>19.17&&t<21.83){
        float power=smoothstep(19.17,19.73,t)*smoothstep(21.83,21.28,t);
        vec2 point=loc.xy-vec2(2.394,1.224);
        float r=length(point);
        float a=atan(point.x,point.y);
        if(id==10&&ln.z>.99&&r<.62){
            float tick=abs(fract(a*8.9126768)-.5);
            float bar=floor(a*8.9126768)*.1121997;
            float band=.204+.086*(.5+.5*cos(bar*6.+t*9.2))*(1.+sin(bar*4.-t*16.3))+.059*pulse;
            float st=smoothstep(.26,.19,tick)*smoothstep(.006,-.002,r-band)*smoothstep(.137,.144,r);
            float trail=smoothstep(.005,.001,abs(r-.099));
            st=max(st,trail);
            color=mix(color,vec3(.135,.093,.078),st*power*.92);
        }
        if(id==1&&ln.z>.99){
            float k=fract(2.*t-.3);
            float line=0.;
            for(int j=0;j<3;j++){
                float ph=fract(k+float(j)/3.);
                float ring=abs(r-1.-ph*.73);
                line+=smoothstep(.009,.002,ring)*(1.-ph);
            }
            color=mix(color,orange,line*power*smoothstep(1.8,2.15,loc.x)*.865);
        }
    }
    frag=vec4(color,1.);
}
