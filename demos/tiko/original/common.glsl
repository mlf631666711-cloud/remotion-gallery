#version 430
uniform float t,amp;
uniform vec2 jitter;
uniform float aa;
in vec2 uv,pos;
out vec4 frag;
const float pi=3.141592654;
const vec3 ivory=vec3(.961,.951,.905), ink=vec3(.089,.088,.087), red=vec3(1.,.284,.064), lemon=vec3(.815,.978,.239);
float sat(float v){return clamp(v,0.,1.);}
float smooth5(float a,float b,float x){
    float y=sat((x-a)/(b-a));return y*y*y*(10.+y*(-15.+6.*y));
}
float sq(float v){return v*v;}
float box(vec2 p,vec2 b,float r){vec2 d=abs(p)-b+r;return length(max(d,0.))+min(max(d.x,d.y),0.)-r;}
mat2 rot2(float a){float s=sin(a),c=cos(a);return mat2(c,s,-s,c);}
float hash(vec2 p){
    vec3 p3=fract(p.xyx*vec3(.1031,.11369,.13787));
    p3+=dot(p3,p3.yzx+19.19);
    return fract((p3.x+p3.y)*p3.z);
}
float mask(float v){return smoothstep(aa,-aa,v);}
float ring(float r,float w){return mask(abs(r)-w);}
float circle(vec2 p, float r){return mask(length(p)-r);}

