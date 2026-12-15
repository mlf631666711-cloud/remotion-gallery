uniform vec3 eye,rightV,upV,forwardV,projection;
uniform float clock,progress,focal,aperture;
uniform vec2 screen;
uniform int shot;
const float PI=3.14159265359;
float sat(float v){return clamp(v,0.,1.);}
float sq(float x){return x*x;}
vec3 ray(vec2 uv) {
    vec2 xy=(vec2(uv.x,1.-uv.y)*2.-1.-projection.xy)/projection.z;
    return forwardV+rightV*xy.x*screen.x/screen.y+upV*xy.y;
}
float hash(vec2 p) {
    vec3 p3 = fract(vec3(p.xyx) * vec3(.1031,.1030,.0973));
    p3 += dot(p3,p3.yzx+33.33);
    return fract((p3.x+p3.y)*p3.z);
}
uniform sampler3D noise3;
vec3 rnd(vec3 q){return textureLod(noise3,q/128.,0.).rgb;}
float noise(vec3 q){return rnd(q).x;}
float fbm(vec3 p){
    return .50*noise(p)+.25*noise(p*2.17)+.145*noise(p*4.62)+.072*noise(p*9.8)+.033*noise(p*19.487);
}
float powerOn(){
    return smoothstep(10.36,11.92,clock)*(.77+.23*sin(1.525*(clock-10.51)));
}
