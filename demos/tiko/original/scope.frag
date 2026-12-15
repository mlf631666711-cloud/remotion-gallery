vec3 matrix(vec2 g){
    vec2 k=floor(g)+.5;
    float val=sin(k.x*.183-t*7.)*6.+sin(k.x*.39+t*4.)*2.3;
    float high=(3.7+amp*6.)*(.52+.41*sin(k.x*.245+t*7.1))+(3.+1.9*sin(k.x*.51-t*9.));
    float wave=(1.-smoothstep(high-.5,high+.5,abs(k.y-val*.6)))*step(.51,mod(k.x+.1,2.));
    float st=step(.28,fract((k.x+44.)/5.5))*step(abs(k.x),44.)*step(abs(k.y+15.),.8);
    wave=max(wave,st*(.16+.84*step(abs(floor((k.x+44.)/5.5)-mod(floor(t*8.),16.)),.15))*smoothstep(16.89,17.34,t));
    float fill=1.-smoothstep(.295,.51,length(fract(g)-.5));
    float kSplit=smooth5(14.06,14.90,t)-smooth5(16.84,17.55,t);
    float top=step(0.,k.y);
    float y=abs(k.y)-12.;
    float offset=k.x*(.28+top*.06)-t*(5.+top*4.);
    float env=abs(.57*sin(offset)+.24*sin(offset*2.-t)+.18*cos(k.x*.74-t*13.));
    float a=1.+5.*env+amp*1.5;
    float line=step(abs(y),a);
    float accent=step(.67,mod(k.x,2.));
    vec3 col=mix(lemon,red,top);
    float ip=mod(t*.5+.44,1.)*100.-50.;
    float h=exp(-sq((k.x-ip)/3.3));
    vec3 newWave=col*(.06+line*(.28+.71*accent)+.2*h)*fill+col*line*.078;
    newWave+=vec3(.063,.066,.062);
    vec3 oldWave=vec3(.074,.082,.079)+lemon*(wave*(.19+fill*.93)+fill*.032);
    float h2=mix(high,a,kSplit);
    float ax=mix(val*.6,mix(-12.,12.,top),kSplit);
    float lin=1.-smoothstep(h2-.5,h2+.5,abs(k.y-ax));
    float level=mix(step(.51,mod(k.x+.1,2.)),.28+.71*accent,kSplit);
    vec3 twin=mix(vec3(.074,.082,.079),vec3(.063,.066,.062),kSplit)
        +mix(lemon,col,kSplit)*(lin*(mix(.19,.078,kSplit)*level+mix(.93,1.,kSplit)*fill*level)+fill*(.032+(.028+.2*h)*kSplit));
    return mix(oldWave,twin,smoothstep(.0,.07,kSplit));
}
void main(){
    vec2 p=pos-jitter;
    float z=smooth5(16.84,17.57,t);
    vec2 grid=p*mix(vec2(19.125,19.),vec2(94./3.65,38./1.437)/1.57,z);
    vec3 c=matrix(grid);
    frag=vec4(c,1.);
}

