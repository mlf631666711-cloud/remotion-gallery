void main(){
    vec2 p=pos-jitter;
    float r=length(p),s=atan(p.y,p.x);
    float flight=smooth5(1.094,1.568,t);
    vec3 c=ivory+.009*p.y;
    float spin=smooth5(.12,1.13,t);
    float radial=smooth5(.43,1.14,t);
    float retreat=smooth5(.83,1.34,t);
    float R=.247+.073*amp+.35*radial+2.10*flight;
    // paired resonance rings
    for(int i=0;i<3;i++){
        float l=fract(t*2.+float(i)/3.);
        float gain=pow(1.-l,1.3);
        float rad=R+.041+l*(.91+radial*.37);
        c=mix(c,ink,ring(r-rad,.0018+.014*gain)*gain);
    }
    float bars=0.;
    for(int i=0;i<12;i++){
        float u=float(i);
        float theta=.11*u*radial;
        vec2 q=rot2(-theta)*p;
        q=vec2(abs(q.x),q.y);
        float h=.052+(.21+.18*sin(u*.93-t*12.3)+amp*.20)*(.88+.12*cos(u*4.-t*7.))*(1.-.042*u);
        float x=.485+u*.122+amp*.1;
        float fill=1.-smooth5(.51+u*.029,.96+u*.029,t);
        bars=max(bars,mask(box(q-vec2(x,0),vec2(.039,h)*fill,.038*fill))*step(.005,fill));
    }
    c=mix(c,ink,bars);
    // traveling ticks collect around the dial
    float angle=mod(s+.61+spin*3.66,2.*pi);
    float da=abs(fract(angle*32./pi)-.5);
    float rad=.77+.092*amp+.82*flight;
    float ticks=smoothstep(.115,.094,da)*ring(r-rad,.037+.032*sin(angle*4.+t*13.));
    c=mix(c,ink,ticks*smoothstep(.27,.74,t)*step(angle,(t-.33)*12.));
    c=mix(c,ink,ring(r-R-.044,.011)*smoothstep(.43,.84,t));
    vec2 q=rot2(3.66*spin)*p;
    c=mix(c,ink,circle(q-vec2(0,rad+.127),.045)*spin);
    c=mix(c,ink,circle(q+vec2(0,rad+.127),.045)*spin);
    vec3 cap=mix(red,vec3(.958,.291,.061),smoothstep(1.31,1.59,t));
    cap+=smoothstep(1.393,1.533,t)*(.006*cos(r/4.57*332.0)-.013);
    c=mix(c,cap,circle(p,R));
    vec2 hand=rot2(-.34+3.65*smooth5(.15,1.45,t))*p/R;
    float index=mask(box(hand-vec2(.0,.696),vec2(.049,.138),.049)*R);
    c=mix(c,ink,index*smooth5(.49,.84,t)*(1.-smooth5(1.31,1.54,t)));
    frag=vec4(c,1.);
}
