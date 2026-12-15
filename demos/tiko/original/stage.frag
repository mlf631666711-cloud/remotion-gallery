uniform vec2 subject;
uniform float shadow,scale;
uniform int variant;
uniform float route;
void main(){
    vec2 p=pos-jitter;
    float r=length(p);
    vec3 c=ivory+(.013-.018*dot(p,p)*.33+.021*p.y);
    float a=smoothstep(5.35,6.38,t)-smoothstep(8.6,9.36,t)+smoothstep(20.96,21.9,t)-smoothstep(25.36,26.74,t);
    float radius=2.68*(smooth5(5.15,6.04,t)-smooth5(8.62,9.36,t)+smooth5(20.81,22.1,t)-smooth5(25.42,26.51,t));
    vec2 target=t<14.?vec2(.62,.21):vec2(.0);
    float edge=length(p-target)-radius;
    c=mix(c,red+vec3(0,.022*p.y,.007*p.y),mask(edge)*step(.0,radius)*step(.001,radius));
    if(t>2.45&&t<6.16){
        vec2 q=p-vec2(.670,.030);
        float l=length(q);
        float phase=atan(q.y,q.x);
        float reveal=smooth5(2.57,3.57,t)-smooth5(5.22,5.95,t);
        float rad=.32+reveal*.737+.032*sin(4.8*t);
        float u=ring(l-rad,.0027);
        float trail=smoothstep(-.75,.31,q.x);
        float tick=abs(fract(phase*24./pi+t*.48)-.5);
        float dots=ring(l-rad-.111,.012)*smoothstep(.065,.028,tick);
        c=mix(c,ink,.27*reveal*trail*u);
        c=mix(c,red,trail*(.46*dots+ring(l-rad-.162,.002)*.63)*reveal);
        float theta=t*1.76+.44;
        vec2 dotc=vec2(sin(theta),cos(theta))*rad;
        c=mix(c,red,circle(q-dotc,.043+.02*amp)*reveal*trail);
        c=mix(c,ink,circle(q+dotc,.024)*reveal*trail);
    }
    if(t>21.&&t<26.85){
        float r1=length(p)-1.96*(1.-smooth5(25.06,26.36,t));
        c=mix(c,ivory,(ring(r1,.009)+ring(r1+.084,.003))*.64);
        c=mix(c,ink,ring(r1-.093,.024)*.87);
    }
    if(t>25.85){
        float k=smooth5(25.85,26.96,t)-smooth5(28.02,28.95,t);
        vec2 q=p-vec2(0,-.122);
        float rad=length(q*vec2(.66,1.));
        float h=atan(q.y,q.x);
        k*=smoothstep(.58,.364,p.y);float teeth=smoothstep(.05,.0,abs(fract(h*28./pi-t*.18)-.5));
        c=mix(c,ink,.38*k*teeth*ring(rad-.786-.03*amp,.041));
        c=mix(c,red,k*ring(rad-.823-.025*amp,.003));
    }
    if(shadow>.0){
        vec2 q=pos-jitter-subject;
        float d=exp(-2.4*(sq(q.x/(scale+.001))+sq(q.y/(.103*scale+.001))));
        float d2=exp(-1.9*(sq(q.x/(scale*1.04+.001))+sq(q.y/(.245*scale+.001))));
        c*=1.-shadow*(.111*d+.089*d2);
    }
    frag=vec4(c,1.);
}
