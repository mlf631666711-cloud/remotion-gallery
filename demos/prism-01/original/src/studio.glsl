uniform vec3 eye;
uniform mat3 cam;
uniform float time;
uniform vec2 size;
uniform float power;
uniform float pulse;
uniform float red;
uniform float sweep;
uniform float gate;
uniform float magn;
const vec3 COLD = vec3(.817,.902,1.07);
const vec3 RED = vec3(1.,.008,.004);
float sq(float a){return a*a;}
float sat(float a){return clamp(a,0.,1.);}
float ramp(float a,float w,float u){return 1.-smoothstep(a-w,a+w,abs(u));}
float gg(float x){return exp2(-1.4427*x*x);}
float h12(vec2 p){
   vec3 p3=fract(vec3(p.xyx)*.1031);
   p3+=dot(p3,p3.yzx+33.33);return fract((p3.x+p3.y)*p3.z);
}
float softbox(vec3 r,vec3 axis,vec3 up,vec2 dim,float softness){
   vec3 u=normalize(cross(axis,up));
   float z=dot(axis,r);if(z<=.01)return 0.;
   vec2 ofs=vec2(dot(u,r), dot(cross(u,axis),r))/z/dim;
   vec2 edge=max(vec2(.034),softness/dim);
   vec2 c=1.-smoothstep(1.-edge,1.+edge,abs(ofs));
   float k=softness/(.1+min(dim.x,dim.y));
   return c.x*c.y*(1.-.27*abs(ofs.y))/(1.+.56*k*k);
}
vec3 studio(vec3 r,vec3 p,float rough){
   // PL03 asymmetrical strips. PL14 moving narrow slit. Unit = mm.
   vec3 rel=cam*r;
   float b=.006+rough*rough*3.25;
   vec3 s=.005+COLD*(.048*pow(max(.0,r.y*.55-.83*r.x),2.) +.026*gg((r.y-.4)*3.65));
   float phase=sin(.85*time-1.);
   vec3 a=normalize(vec3(-122.+18.*phase,82.,62.)-p);
   s+=COLD*5.6*softbox(rel,a,vec3(-.27,1.,-.16),vec2(.27,1.14),b);
   s+=COLD*1.21*softbox(rel,normalize(vec3(-.1,.93,.59)),vec3(.99,-.14,.04),vec2(.48,1.5),b+.12);
   s+=vec3(1.,.979,.947)*4.2*softbox(rel,normalize(vec3(118.,36.,26.+32.*phase)-p),vec3(.06,1.,0.),vec2(.138,.94),b);
   s+=COLD*7.5*softbox(rel,normalize(vec3(51.+12.*phase,-8.,-74.)-p*.29),vec3(.2,1.,.01),vec2(.083,.95),b);
   s+=COLD*6.5*softbox(rel,normalize(vec3(-.78,-.3,-.74)),vec3(.2,1.,-.06),vec2(.18,.68),b);
   s+=COLD*1.42*softbox(rel,normalize(vec3(-.3,-.86,.17)),vec3(.98,-.04,.12),vec2(.062,1.24),b);
   s+=COLD*4.55*softbox(rel,normalize(vec3(sweep,.33,1.)-p*.008),vec3(-.31,1.,.05),vec2(.058,.98),b);
   s+=COLD*.31*softbox(rel,normalize(vec3(sweep-.15,.38,1.)-p*.01),vec3(-.31,1.,.05),vec2(.32,.95),b+.23);
   s+=RED*red*4.3*softbox(rel,normalize(vec3(.93,-.41,-.21)),vec3(.8,.72,.1),vec2(.145,1.31),b);
   return s;
}

