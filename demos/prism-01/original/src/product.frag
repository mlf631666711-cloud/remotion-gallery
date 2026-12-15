#version 430
#include studio
in vec3 P;
in vec3 N;
in vec3 local;
in vec2 uv;
flat in int part;
flat in int mi;
layout(location=0) out vec4 frag;
uniform vec3 color[40];
uniform vec3 params[40];
uniform sampler2D decals;
uniform sampler2D under;
uniform float spectrum[38];
uniform float opening;
uniform float dial;
uniform float zoom;
uniform float separation;
uniform float detail;
uniform mat4 lamp;
uniform sampler2DShadow shadowDepth;
float castShadow(vec3 x,vec3 n) {
    vec3 q=(lamp*vec4(x+n*.059,1.)).xyz*.5+.5;
    if(max(abs(q.x-.5),abs(q.y-.5))>.496)return 1.;
    q.z-=.00066;
    float s=0.;
    vec2 dir=vec2(1.,0.);
    for(int j=0;j<10;j++){
        dir=mat2(-.73737,.67549,-.67549,-.73737)*dir;
        s+=texture(shadowDepth,q+vec3(dir*.00021*float(j),0.));
    }
    return s*.1;
}

float scalarHash(float p){return fract(37.36*fract(p*.172)*fract(p*.659));}
float rand3(vec3 p){
   p=fract(p*vec3(.1031,.1030,.0973));p+=dot(p,p.yxz+33.33);return fract((p.x+p.y)*p.z);
}
vec3 fresnel(vec3 f0,float ndv){return mix(f0,vec3(1),pow(max(0.,1.-ndv),4.98));}
void main(){
   vec3 cfg=params[mi];float rough=cfg.x;float metal=cfg.y;int fx=int(cfg.z+.02);
   float depth=gl_FragCoord.w; depth=1./depth;
   vec3 c=color[mi];
   vec3 V=normalize(eye-P);
   vec3 n=normalize(N);
   if (fx==1 && texture(decals,uv).r<.37) discard;
   if(fx==8){
       frag=vec4(.00015,.00017,.00025,-depth);return;
   }
   vec2 st=gl_FragCoord.xy/size;
   float nv=sat(dot(n,V));
   vec2 xy=local.xy-vec2(0,11.5);
   float radius=length(xy);
   float ao=1.;
   float grad=length(fwidth(local));
   vec3 pos=floor(local*vec3(59.9,59.9,60.3));
   float grain=rand3(pos)-.5;
   float coarse=rand3(floor(local*12.87))-.5;
   vec3 normalnoise=vec3(grain,rand3(pos.yzx+.4)-.5,rand3(pos.zxy-.91)-.5);
   float wave=gg(((cam*P).x+.34*(cam*P).y-sweep*58.)/12.);
   float illum=power*(1.+wave*.56);
   vec3 r=reflect(-V,n);
   float bright=0.;
#ifdef GLASS
   if (nv<.001) discard;
   float edge=pow(1.-nv,3.);
   float flatness=max(0.,n.z);
   vec2 lateral=(cam*n).xy;
   vec2 refr=-lateral*vec2(1.,1.7778)*zoom/depth*(fx==9?.6:1.15);
   if (local.y>36. && n.y>.995) refr=vec2(0.);
   vec2 rf=st+refr;
   vec4 src=texture(under,rf);
   if(src.w<depth+.054){rf=st;src=texture(under,st);}
   // short path chromatic dispersion, denser tint near contact edge
   if(length(rf-st)<.0000005)refr=vec2(0.);
   vec3 back=vec3(texture(under,rf+refr*.0038).r,src.g,texture(under,rf-refr*.0038).b);
   vec3 S=studio(r,P,.114)*power;
   float glancing=smoothstep(.85,.999,abs(n.z));
   S/=1.+S*glancing*1.85;
   vec3 transmit=vec3(.86,.913,.954)*back*(1.-.85*edge);
   vec3 rgb=transmit + S*(.026+.68*edge)*mix(1.,.27,flatness);
   float apex=1.-max(max(abs(n.x),abs(n.y)),abs(n.z));
   float ridge=smoothstep(.001,.23,apex);
   rgb+=COLD*power*(.0016+.028*edge+.013*ridge);
   rgb+=S*(ridge*.145);
   rgb+=studio(refract(-V,n,1./1.51),P,.084)*power*.097*(edge+ridge);
   float shine=gg(dot(P.xy,vec2(1.,.33))*.105-sweep*3.77);
   float flare=gg(dot(P.xy,vec2(1.,.33))*.16-sweep*5.74-.82);
   // angled scuff-free plane catches a narrow travelling bank of white strips
   float strip=(shine*.035+flare*.007)*(1.-.72*separation);
   rgb+=COLD*strip*flatness*power*(fx==9?1.:.23);
   if(fx==10){
       rgb=rgb/(1.+.72*rgb);
       rgb+=COLD*(.019+.019*wave)*power*abs(n.x);
   }
   rgb+=RED*.028*(red*edge+gg(length(local.xy-vec2(23.,16.))/6.));
   float focus=(src.a>depth+8. || src.a>500.)? depth : mix(src.a,depth,.19+.74*edge);
   frag=vec4(rgb,focus);
#else
   if(fx==2){
      // concentric turning marks and radial anisotropic reflections
      vec2 rn=normalize(P.xy-vec2(0,11.5)+.000001);
      vec2 tangent=vec2(-rn.y,rn.x);
      vec3 vlight=normalize(vec3(-.54,.84+.27*cos(2.5*time),.62)+V);
      vec3 vlight2=normalize(vec3(1.2,.41,.87)+V);
      float spread=abs(dot(tangent,vlight.xy));
      float spread2=abs(dot(tangent,vlight2.xy));
      float cut=sin(147.*radius)*.44+sin(83.8*radius)*.22+scalarHash(floor(radius*37.))*.7-.35;
      cut*=1.-smoothstep(.009,.063,grad);
      float face=smoothstep(.87,.997,n.z);
      bright=(.025+.81*gg(spread*8.)+.31*gg(spread*3.63)+.52*gg(spread2*9.2)+.11*gg(spread2*3.4))*(1.+cut*.46+grain*.094)*face;
      bright*=.79+.28*wave;
      c*=1.+.17*cut;
      if (radius>14.09 && radius<14.53){
         float grooves=.5+.5*cos((radius-14.13)*69.);
         bright*=mix(.31,1.,grooves);
         c*=.735+.23*grooves;
      }
   }
   if(fx==7){
      float s=step(.64,fract(local.y*5.+step(.56,fract(local.x/4.))*local.x*5.));
      c*=.86+.24*s;
   }
   float micro=(.59+.41*(1.-smoothstep(.014,.114,grad)))*detail;
   rough+=micro*(.032*grain+.037*coarse);
   n=normalize(n+micro*normalnoise*(metal*.072+.013)*min(.8,rough*2.));
   nv=sat(dot(n,V)); r=reflect(-V,n);
   vec3 nc=cam*n;
   float d= .098+.83*max(0.,dot(nc,normalize(vec3(-.59,.76,.85))))+.21*max(0.,dot(nc,normalize(vec3(.85,.36,.28))))+.077*max(0.,-nc.y);
   d+=wave*.22;
   vec3 base=pow(c,vec3(2.22));
   vec3 spec=mix(vec3(.035),base,metal);
   vec3 env=studio(r,P,rough);
   float rnFlat=smoothstep(.91,.997,abs(n.z));
   float sc=castShadow(P,n);
   float matte=rnFlat*(fx==2?.84:fx==6?1.:.7);
   env*=mix(1.,.74,rnFlat)/(1.+env*matte*1.48);
   if(part==0&&abs(n.y)>.985)env/=1.+env*.59;
   if(part==3&&abs(n.x)>.985)env/=1.+env*2.86;
   if(fx==2)env/=1.+env*1.26;
   if(fx==1)env*=.41;
   if(fx==6)env*=.16;
   vec3 rim=fresnel(spec,nv);
   vec3 col=base*d*(1.-metal*.865)+rim*env*(1.-.46*rough);
   col+=base*bright*COLD*1.26;
   if(fx==5){
       col+=RED*(.084+.32*(1.-nv)+red*.091);
   }
   if(part==0 && radius>7. && radius<14. && P.y>-3. && local.z>3.65)col*=.69;
   float led=0.;
   vec3 emission=vec3(0.);
   if(fx==3){
      float a=mod(atan(xy.y,xy.x)+2.*3.14159,2.*3.14159);
      led=(.07+2.4*smoothstep(.06,.35,opening)*(.82+.18*pulse));
      led*=.07+.93*smoothstep(-.028,.028,opening*1.26-(1.-a/6.283));
      emission=COLD*led;
   }
   if(fx==4||fx==12) {
      col*=vec3(1.,.31,.29);
      emission=vec3(1.,.003,.002)*(.125+1.61*opening+1.8*pulse);
      if(part==6) emission*=vec3(1.15,1.,1.);
   }
   if(fx==6){
      int u=clamp(int(uv.x+.1),0,37);float v=abs(uv.y-5.);
      float live=smoothstep(10.04+float(u)*.01,10.19+float(u)*.01,time);
      float bar=spectrum[u];
      float q=live*(.016+(1.-smoothstep(bar-.54,bar+.13,v)));
      emission=(u>33 || (v>3.2 && u>24)?RED*2.4:COLD)*q*(2.14+.23*pulse);
      col=col*.018+vec3(.009);
   }
   if(fx==11)emission=RED*(4.65+1.7*pulse);
   if(part==0 && local.z<4.75 && local.z>1.7){
      ao*=1.-.57*(1.-smoothstep(17.,20.8,radius))*(1.-separation);
      ao*=.67+.33*smoothstep(0.,1.9,22.3-abs(P.x));
   }
   if(part==5)ao*=.67+.33*smoothstep(15.7,17.1,radius);
   if(abs(local.x)>22. && local.z<4.9)ao*=.82;
   vec3 lit=col*illum*ao*mix(.31,1.,sc)*(1.+.046*grain+.044*coarse);
   // practical red spill from the index and the internal status lamp
   if(part==0 || part==6 || part==5){
       float dist=length(vec3(P.xy-vec2(-sin(dial)*12.487,11.5+cos(dial)*12.487),P.z-10.6));
       lit+=RED*(.172+.164*pulse)*gg(dist*.31)*(1.-separation);
       if(part==0)lit+=RED*gg(radius*.254)*separation*(.14+.12*pulse);
   }
   if(part==0 && local.y>37. && abs(n.y)>.72){
      vec2 q=vec2(local.x-(local.x< -5.?-12.:1.3),local.z);
      vec2 axial=normalize(q+1.e-5);
      float reflection=gg(dot(axial,normalize(vec2(-.31+1.8*sin(3.*time),.93)))*3.);
      if(local.y>39.1)lit*=.58+.68*reflection+.18*sin(length(q)*178.)*(1.-smoothstep(.015,.061,grad));
      if(local.y<38.1 && fx==1)lit+=.1*COLD;
   }
   if(part==0&&local.y>37. && length(vec2(local.x-1.3,local.z))<1.77 && local.y<38.32)lit*=.051;
   if(part==0&&local.y>37. && length(vec2(local.x+12.,local.z))<2.24 && local.y<38.32)lit*=.051;
   if(part==0 && separation>.01 && local.y<36.)lit*=1.+separation*.35;
   if(part==2 || part==3 || part==1){
      lit+=separation*COLD*(.019+max(0.,.57*n.z)*.036)*(.35+.65*wave);
      lit+=separation*RED*(.065*gg((cam*P).x*.066+2.63))*(.34+.66*abs(n.x));
   }
   frag=vec4(lit+emission,depth);
#endif
}

