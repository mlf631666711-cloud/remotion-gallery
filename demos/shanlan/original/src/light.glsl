in vec3 P,N;
out vec4 result;
uniform int matID;
uniform float mirror;
uniform sampler2D foliage,stamp,minerals,reflected;
const vec3 lightDir=vec3(-1.,.907,.62);
const vec3 sunTint=vec3(1.,.885,.7);
const vec3 sky=vec3(.858,.930,1.);
const vec3 rice=vec3(.97,.909,.797);
const vec3 gold=vec3(1.,.59,.24);
float stripe(float x,float halfWidth,float softness){
    return 1.-smoothstep(halfWidth-softness,halfWidth+softness,abs(x));
}
float slat(float x,float repeatSize,float halfWidth,float softness){
    float u=abs(mod(x+repeatSize*.5,repeatSize)-repeatSize*.5);
    return stripe(u,halfWidth,softness);
}
float leaves(vec2 q,float softness){
    vec2 move=(rnd(vec3(q*.96,clock*.42)).xy-.5)*.109+vec2(.063*sin(.8*clock+q.y),.07*cos(.91*clock+.77*q.x));
    float fine=textureLod(foliage,.5+(q+move)/12.,softness).r;
    float broad=textureLod(foliage,.5+(q.yx*vec2(-.76,1.2)-move*1.87+vec2(1.7,-1.3))/12.,softness+1.16).g;
    return (1.-.92*fine)*(1.-.82*broad);
}
vec2 sunMap(vec3 p){return p.zy+lightDir.zy*p.x;}
float window(vec3 p) {
    vec2 q=sunMap(p);
    float wall=matID==6?1.:0.;
    float movement=.023*clock;
    q+=vec2(.23+movement,.17+movement*.65);
    if(shot==0)q+=vec2(.37+1.2*progress,-1.77+.8*progress);
    if(shot==1)q+=vec2(.1,-.4);
    if(shot==2)q+=vec2(.49,-.91);
    if(shot==3)q+=vec2(.56,-1.24);
    if(shot==5)q+=vec2(-.25,-.73);
    float s=.064+wall*.086+max(p.x,-2.)*.009;
    float bars=slat(q.x+1.22,2.52,.100,s);
    bars=max(bars,slat(q.y+1.18,3.47,.146,s));
    bars=max(bars,slat(q.x+1.00,2.52,.030,s)*.74);
    bars=max(bars,slat(q.y+1.448,3.47,.04,s)*.81);
    float limit=smoothstep(-3.85,-3.49,q.y)*(1.-smoothstep(4.1,4.51,q.y));
    float mat=leaves(q+vec2(.25,.2),2.68+wall*.79);
    return (.005+.995*(1.-bars))*(.022+.978*mat)*limit;
}
float ellip(vec3 p,vec3 c,vec3 rad) {
    vec3 q=(p-c)/rad;
    vec3 v=normalize(lightDir/rad);
    float t=max(0.,-dot(v,q));
    float l=length(q+v*t);
    float b=.024+.024*t;
    return 1.-smoothstep(1.-b,1.+b,l);
}
float shade(vec3 p) {
    float v=ellip(p,vec3(0,.652,0),vec3(.993,.644,.993));
    v=max(v,ellip(p,vec3(0,1.,0),vec3(.772,.416,.772)));
    v=max(v,ellip(p,vec3(0,1.32,0),vec3(.387,.212,.387)));
    v=max(v,ellip(p,vec3(0,1.53,0),vec3(.201,.157,.201)));
    return 1.-.989*v;
}
float lightbox(vec3 r,vec3 normalL,vec2 sz,float penumbra){
    vec3 tangent=normalize(cross(normalL,vec3(0,1,0)));
    vec3 bitangent=cross(tangent,normalL);
    if(dot(r,normalL)<=0.)return 0.;
    vec2 xy=vec2(dot(tangent,r),dot(bitangent,r))/dot(r,normalL);
    return stripe(xy.x,sz.x,penumbra)*stripe(xy.y,sz.y,penumbra);
}
vec3 floorLight(vec3 rd){
    float r=length(P.xz);
    if(shot==4){
        vec2 uv=gl_FragCoord.xy/screen;
        float ripple=0.;
        float dr=0.;
        for(int j=0;j<3;j++){
            float dt=clock-17.34-float(j)*2.46;
            float phase=r-.7-1.31*dt;
            float a=exp(-sq((phase+.16)*2.7))*smoothstep(.78,1.53,r)*exp(-.24*r);
            ripple+=a*sin(phase*27.);
            dr+=a*cos(phase*27.);
        }
        float flow=fbm(vec3(P.x*1.3,P.z*4.,clock*.37))-.5;
        vec2 offset=vec2(flow*.002,.0074*dr+.012*flow);
        float dist=abs(P.z);
        vec3 refl=textureLod(reflected,uv+offset,1.65+min(dist*.64,2.85)).rgb;
        float l=.017+.026*exp(-sq((P.x+1.9)*.66))+.013*flow;
        vec3 a=vec3(l*.71,l*.88,l);
        a+=refl*(.26+.14*dr)*smoothstep(.67,1.17,r);
        a+=vec3(.4,.44,.46)*(.029*ripple+.115*pow(max(dr*1.52,0.),6.));
        return max(vec3(.001),a)*(1.-.83*exp(-max(0.,r-.63)*5.6));
    }
    float wall=matID==6?1.:0.;
    vec2 st=matID==6?P.xy:P.xz;
    float grain=fbm(vec3(st*4.5,16.))-.5;
    float surface=fbm(vec3(st*48.,8.))-.5;
    vec2 speck=texture(minerals,st*.877).rg;
    float scuff=fbm(vec3(st*vec2(15.,167.),7.))-.5;
    float micro=1.+.144*grain+.153*surface+.084*scuff+.17*(speck.x-.5)-.084*speck.y;
    vec3 base=mix(vec3(.734,.689,.593),vec3(.921,.884,.794),wall)*micro;
    float win=window(P)*shade(P);
    vec2 filmPos=gl_FragCoord.xy/screen;
    float bounce=.064+.027*noise(P*.72)+.021*exp(-sq(P.x+1.));
    if(shot==0){
        float strip=smoothstep(.24,.70,filmPos.x+.34*filmPos.y);
        win=mix(.63+.13*win,.145*win,strip); bounce*=.65;
    }
    if(shot==2){win*=.39;bounce*=.58;}
    if(shot==3){win*=.071;bounce*=.22;}
    if(shot==5){
        float clear=(1.-smoothstep(.328,.515,filmPos.x))*(1.-smoothstep(.535,.696,filmPos.y));
        float canopyShade=smoothstep(.348,.694,filmPos.x+.14*(.47-filmPos.y)+.085*grain)
                      *(1.-smoothstep(.258,.725,filmPos.y));
        bounce=mix(bounce,.73,clear);
        win=mix(win,win*.27+.27,clear);
        win*=1.-.967*canopyShade;
        bounce*=1.-.43*canopyShade;
    }
    vec3 col=base*(sky*bounce+sunTint*win*1.42);
    if(matID==0){
        float occlusion=(.08+.92*smoothstep(.535,.92,r))*(1.-.72*exp(-max(0.,r-.73)*2.25));
        col*=occlusion;
        col+=gold*.053*powerOn()*exp(-max(0.,r-.672)*9.);
        col+=vec3(.024)*exp(-sq(P.x/.93)-sq((P.z-1.)/.94))*occlusion;
    }else{
        col*=1.-.48*exp(-max(0.,P.y)*2.4);
    }
    return col;
}
vec3 product(vec3 V){
    float radius=length(P.xz);
    float angle=atan(P.x,P.z);
    vec2 u=vec2(angle,P.y);
    vec2 grain=texture(minerals,u*.59).rg;
    vec2 grain2=texture(minerals,u*1.741+vec2(.81,.2)).rg;
    float turn=sin(P.y*290.+noise(vec3(P.xz*2.,P.y*32.))*2.);
    vec3 n=normalize(N);
    vec3 tiny=rnd(P*417.)-.5;
    vec3 fine=rnd(P*109.)-.5;
    vec3 details=tiny*.041+fine*.016+(rnd(P*21.)-.5)*.012;
    if(matID==1)n=normalize(n+details+vec3(0,.0025*turn,0));
    vec3 L=normalize(lightDir);
    vec3 R=reflect(-V,n);
    float nv=sat(dot(n,V));
    float fres=.042+.958*pow(1.-nv,5.);
    float win=window(P);
    float key=sat(dot(n,L)*.92+.08);
    float hemi=.045+.067*sat(n.y*.57+.55);
    vec3 hd=normalize(vec3(-1.,.78,-.58));
    float soft=sat(dot(n,hd)*.65+.35);
    float ground=sat(-n.y);
    vec3 fill=sky*hemi+vec3(.063,.055,.044)*ground;
    vec3 light=fill+.255*soft*rice+1.7*sunTint*key*(.047+.953*win);
    float ndh=sat(dot(n,normalize(L+V)));
    float flash=pow(ndh,132.)*1.46+pow(ndh,18.)*.054;
    float strip=lightbox(R,normalize(vec3(.75,.45,-.82)),vec2(.12,1.19),.14);
    float box=lightbox(R,normalize(vec3(-.99,.51,.07)),vec2(.4,.926),.185);
    float band=lightbox(R,normalize(vec3(-.8,.64,-.67)),vec2(.127,1.24),.142);
    float edge=pow(sat(1.-nv),3.7);
    vec3 highlights=fres*(rice*(box*1.92+band*2.47)+sky*strip*1.19)+sunTint*(flash*win*.82);
    highlights+=sky*(.09+.18*soft)*edge;
    if(shot==0){
        light*=.52+.30*progress;
        light*=.39+.61*smoothstep(-.96,.32,dot(n,normalize(vec3(-1.,.5,-.34))));
        highlights*=.73;
    }
    if(shot==3){
        light=light*.59+sky*.26*soft;
        highlights*=1.1;
    }
    if(shot==4){
        light=vec3(.033,.039,.044)+.23*sky*sat(n.y)+.82*rice*pow(soft,1.64)+.047*rice*ground;
        highlights=(rice*band*4.3+sky*strip*2.42)*fres+sky*.12*edge;
    }
    float closeAO=1.-.51*exp(-max(0.,P.y-.17)*11.);
    float well=smoothstep(.065,.185,radius);
    vec3 col=vec3(.0);
    if(matID==1) {
        float mot=fbm(P*7.1)-.5;
        float ivory=.89+.049*mot+.006*turn+.101*(grain.x-.5)+.08*(grain2.x-.5)-.31*grain.y-.21*grain2.y;
        vec3 glaze=ivory*vec3(.982,.95,.867);
        vec2 sp=vec2(angle/.414+.5,(.487-P.y)/.207+.5);
        float mark=texture(stamp,clamp(sp,vec2(0),vec2(1))).r;
        mark*=step(abs(sp.x-.5),.5)*step(abs(sp.y-.5),.5);
        glaze=mix(glaze,vec3(.202,.154,.093),mark*.93);
        col=(light*glaze+highlights*(1.-.61*grain.y))*(.215+.785*well)*closeAO;
        col+=mark*(.048+strip*.31+box*.29)*gold;
        float inscribed=1.-smoothstep(.16,.61,dot(col,vec3(.25,.6,.15)));
        if(shot==4||shot==5||shot==1)col+=mark*.161*inscribed*vec3(1.,.71,.38);
        col+=gold*powerOn()*(.107*exp(-abs(P.y-.16)*25.)+.048*exp(-abs(P.y-1.589)*29.)*(1.-well));
    }else if(matID==2){
        float f=fbm(vec3(angle*4.,P.y*93.+noise(P*4.)*2.,.2));
        float t=fbm(vec3(angle*13.,P.y*357.+f*4.,.2));
        vec3 wood=vec3(.062,.047,.035)*(.44+.98*f+.39*t);
        col=(wood*light+.12*highlights+sky*.008*pow(1.-nv,2.))*(.27+.73*smoothstep(0.,.052,P.y));
        col+=.145*powerOn()*gold*exp(-abs(P.y-.146)*65.);
    }else if(matID==3){
        col=rice*(.023+.074*light)+gold*powerOn()*5.01;
    }else if(matID==4){
        float shine=.18+.175*sat(rnd(P*71.).x);
        col=gold*(.08*light+highlights*1.1+shine*(.129+.28*abs(n.y))+.11*box+.48*powerOn());
    }else col=vec3(.016,.013,.010)*(.22+light);
    return col;
}
void main(){
    vec3 view=eye*vec3(1,mirror,1)-P;
    float depth=dot(P*vec3(1,mirror,1)-eye,forwardV);
    vec3 colour=(matID==0||matID==6)?floorLight(normalize(view)):product(normalize(view));
    result=vec4(colour,depth);
}
