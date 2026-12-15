uniform float b;
uniform vec2 resolution,jitter;
const float PI=3.14159265359, TAU=6.28318530718, ar=16./9.;
const vec3 warm=vec3(.964,.949,.895), chalk=vec3(.976,.971,.938), ink=vec3(.053,.054,.064), verm=vec3(1.035,.225,.065), blue=vec3(.099,.213,1.015);
float sat(float x){return clamp(x,0.,1.);}
float sq(float x){return x*x;}
float s(float a,float z,float x){float t=sat((x-a)/(z-a));return t*t*(3.-2.*t);}
float q(float a,float z,float x){float t=sat((x-a)/(z-a)); return t*t*t*(10.+t*(-15.+6.*t));}
float outc(float a,float z,float x){float t=1.-sat((x-a)/(z-a)); return 1.-t*t*t;}
float hit(float a,float l,float x){float t=sat((x-a)/l); return 4.*t*(1.-t);}
mat2 rot(float a){float c=cos(a),h=sin(a);return mat2(c,h,-h,c);}
vec2 dir(float a){return vec2(cos(a),sin(a));}
vec3 spin(vec3 v,vec3 r){v.xy=rot(r.z)*v.xy;v.xz=rot(r.y)*v.xz;v.yz=rot(r.x)*v.yz;return v;}
float cam(){return 6.;}
float bounce(float t){return .68*hit(2.,2.,t)+.39*hit(4.,1.5,t)+.19*hit(5.5,1.,t)+.07*hit(6.5,.55,t);}
vec2 toss(float t){
 float x=1.023*(1.-s(.23,2.,t));
 float y=.026*sin(t*TAU)*s(.4,0.,t)-.083*s(.0,.22,t)+.083*s(.22,.48,t)+.625*hit(.24,1.76,t);
 return vec2(x,y);
}
float lens(float t){return (.345-.095*s(.2,1.82,t)+.043*s(3.,5.,t)-.065*s(5.,6.8,t))*exp(2.43*q(6.81,8.08,t)-2.63*outc(8.,10.1,t)-1.3*s(8.4,11.5,t));}
vec3 planeNormal(float t){float a=(1.19*s(2.12,4.58,t)-.24*s(4.6,5.45,t)-.95*q(5.55,7.55,t));return vec3(rot(.32*sin((t-3.)*1.75))*vec2(0,sin(a)),cos(a));}
vec3 planeOffset(float t){return vec3(.38*sin((t-3.)*1.65)*s(2.3,4.6,t)*s(6.95,5.3,t),-.45*s(2.18,4.25,t)*s(6.95,5.43,t),0.);}
vec3 object0(float t){return vec3(toss(t),0.)+planeOffset(t)+planeNormal(t)*(bounce(t)+.27*s(1.6,2.,t)*s(7.8,6.4,t));}
float opening(float t){return s(55.,58.,t);}
float aspect(vec2 v){return length(v/vec2(ar,1));}
float hash(vec2 p){vec3 p3=fract(vec3(p.xyx)*vec3(.1031,.1030,.0973));p3+=dot(p3,p3.yzx+33.33);return fract((p3.x+p3.y)*p3.z);}
float bell(float x,float r){return exp(-sq(x/r));}
float endSize(float t){return mix(.175,.345,s(56.15,58.7,t));}
vec2 endPos(float t){
 return vec2(1.023*outc(56.1,60.25,t)-.13*hit(58.25,2.,t),.545*hit(56.,2.25,t)+.26*hit(58.25,2.,t)+.091*hit(60.25,1.,t)+.032*hit(61.25,.58,t));
}
float pinch(float t){return -.18*bell(t-.242,.119)+.12*bell(t-.52,.18)-.18*bell(t-2.,.09)-.095*bell(t-4.,.09)-.064*bell(t-5.5,.08);}

