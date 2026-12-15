#version 430
#include studio
in vec2 st;
layout(location=0) out vec4 frag;
uniform sampler2D src;
uniform sampler2D via;
uniform sampler2D title;
uniform float aperture;
uniform float focus;
uniform float scale;
uniform float noise;
uniform float frame;
uniform float lock;
uniform float sh;
uniform float intensity;
vec3 cyc(vec2 q){
    // deep charcoal cyclorama with a diagonal light pool
    vec2 v=(q-.5)*vec2(1.777778,1.);
    v.x-=.26*lock;
    float grad=.31*v.x+v.y;
    float l=gg((grad-.18-.09*sin(.69*time))/.42)*gg((v.x+.18)/.89);
    float l2=gg(length(v-vec2(.53,.21))/.59);
    vec3 bg=mix(vec3(.00115,.0013,.0016),vec3(.0076,.0088,.0101),l)*(.48+.52*power);
    bg+=vec3(.0087,.0104,.0128)*l2;
    bg+=vec3(.0033,.0035,.0042)*gg((grad-.37)/.22);
    bg+=vec3(.0065,.0002,.00013)*red*gg((v.x-.73)/.36)*gg((v.y+.15)/.26);
    return bg;
}
float linearize(float v){return 65./(650.-v*649.9);}
void main(){
   vec4 c=texture(src,st);
#ifdef AO
   if(c.w==0.){frag=vec4(cyc(st),640.);return;}
   if(c.w<0.){
       vec2 xy=(st-.5)*vec2(1.,.5625);
       float iris=smoothstep(5.224,5.412,time);
       float live=smoothstep(0.,.31,iris-1.69*length(xy));
       vec3 col=texture(via,st).rgb*live;
       col+=RED*.031*gg((time-5.304)*11.5)*gg(length(xy)*13.);
       frag=vec4(col+.00016,abs(c.w));return;
   }
   if(c.w>590.){frag=c;return;}
   // two-sided horizon pairs reject flat, slanted surfaces
   float oc=0.;
   float ang=h12(gl_FragCoord.xy)*6.28318;
   vec2 dir=vec2(cos(ang),sin(ang));
   float pix=scale*c.w;
   for(int j=0;j<14;j++){
      dir=mat2(-.73737,.67549,-.67549,-.73737)*dir;
      float du=.1+float(j)*.079;
      float r=du*du*3.2+pix;
      vec2 o=dir*(r/pix)/size;
      float a=texture(src,st+o).a;
      float b=texture(src,st-o).a;
      vec2 h=c.w-vec2(a,b);
      vec2 f=h*inversesqrt(h*h+vec2(r*r));
      f*=1.-smoothstep(vec2(1.+r*.6),vec2(4.+r),abs(h));
      oc+=max(0.,f.x+f.y-.067)*(.95-.27*du);
   }
   c.rgb*=.16+.84*exp(-.149*oc);
   frag=c;
#endif
#ifdef LENS
   float rad=min(size.x*.016,aperture*size.x*abs(1.-focus/max(c.w,.1)));
   float zmax=focus*.53;
   if(rad<.59 || c.w>500.) {frag=vec4(c.rgb,1);return;}
   vec3 acc=c.rgb;float samples=1.;
   float phi = h12(gl_FragCoord.xy+frame*.14)*6.283185;
   vec2 v=vec2(cos(phi),sin(phi));
   int count=int(min(52.,5.+rad*2.6));
   for(int i=1;i<=count;i++){
      v=mat2(-.73737,.67549,-.67549,-.73737)*v;
      vec2 uv=st+v*sqrt(float(i)/float(count))*rad/size;
      vec4 k=texture(src,uv);
      float weight=1.-.94*smoothstep(.001,.037,(c.w-k.w)/focus);
      acc+=k.rgb*weight;samples+=weight;
   }
   frag=vec4(acc/samples,1.);
#endif
#ifdef GRADE
   vec2 p=st-.5;
   vec2 distortion=p*(.00073*dot(p,p)+.0001);
   vec3 raw=vec3(texture(src,st+distortion).r,c.g,texture(src,st-distortion).b);
   vec3 fog=vec3(0.);
   float w=log2(size.x/1920.);
   for(int i=1;i<=6;i++){
        float v=w+float(i)+.63;
        vec3 q=textureLod(src,st,v).rgb;
        fog+=max(q-.135,0.)*.031 + q*.0046;
   }
   raw=raw+fog;
   raw*=intensity*(1.-.89*dot(p,p));
   // K1S1 toe, highlight roll-off, luminance-preserving reds
   vec3 x=raw*1.10;
   vec3 lo=x*1.19;
   vec3 film=(x*(2.13*x+.14))/(x*(2.1*x+.77)+.17);
   film=mix(lo,film,smoothstep(.004,.102,x));
   vec3 outColor=pow(clamp(film,0.,1.),vec3(1./2.22));
   frag=vec4(pow(outColor,vec3(1.095))*sh,sh);
#endif
#ifdef OUT
   vec3 rgb=pow(max(c.rgb/max(.001,c.w),vec3(0)),vec3(1.));
   vec2 u=vec2(st.x,1.-st.y);
   if(lock>.001 && u.x<.54){
        vec2 coord=(u-vec2(.088,.391))/vec2(.397,.397*16./9.*.356);
        if(all(greaterThan(coord,vec2(0)))&&all(lessThan(coord,vec2(1)))){
           vec2 uv=coord;
           float lag=smoothstep(0.,.95,coord.x);
           float k=smoothstep(0.,.59,lock-lag*.35);
           if(coord.y>.635)k=smoothstep(.34,.94,lock);
           uv.y-=(1.-k)*.159;
           vec4 tx=texture(title,uv);
           rgb=mix(rgb,tx.rgb,k*tx.a);
        }
   }
   float g=h12(gl_FragCoord.xy+17.13*frame)+h12(gl_FragCoord.yx-21.73*frame)-1.;
   rgb+=noise*g;
   frag=vec4(rgb,1.);
#endif
}
