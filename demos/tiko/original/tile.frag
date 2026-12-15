uniform int key;
uniform float act,progress,flip,drive;
uniform vec2 dims;
uniform sampler2D glyph;
void main(){
    vec2 local=(uv-.5)*dims;
    float frame=box(local,dims*.5,mix(.088,0.,progress));
    float edge=mask(frame);
    vec3 bg=ivory, fg=ink;
    vec3 base=key==3?vec3(.21,.2,.19):key==7?red:ivory;
    vec3 line=key==3||key==7?ivory:ink;
    if(key==0){bg=red;fg=ink;}
    if(key==1){bg=red;fg=ink;}
    if(key==2){bg=ink;fg=ivory;}
    if(key==3){bg=lemon;fg=ink;}
    if(key==4){bg=ink;fg=lemon;}
    if(key==5){bg=ivory;fg=red;}
    if(key==6){bg=ink;fg=ivory;}
    if(key==7){bg=ink;fg=ivory;}
    float wipe=smoothstep(.0,.11,progress*1.13-uv.y*.84-uv.x*.17);
    bg=mix(base,bg,wipe);fg=mix(line,fg,wipe);
    vec2 q=(uv-.5)*vec2(dims.x/dims.y,1.);
    float st=1.+progress*.48+act*.19;
    float maskv=0.;
    float b=t*2.;
    vec3 c=bg;
    float ww=aa/dims.y;
    if((key<2||key>5)&&flip>=.5){
        vec2 at=(uv-.5)*vec2(.92,1.02)/(.65+.026*act);
        float a=texture(glyph,vec2(.5+at.x,.5-at.y)).r;
        c=mix(c,fg,a*step(max(abs(at.x),abs(at.y)),.5));
    }else{
        if(key==0){
            float r=length(q)/st;
            maskv=mask(r-.197);
            maskv+=ring(r-.246,.008+.011*progress);
            maskv+=ring(r-.311,.026*progress)*progress;
            maskv+=ring(r-.397,.008*progress)*progress;
        }
        if(key==1){
            for(int j=-2;j<=2;j++){
                float k=float(j);
                float h=mix(.223-abs(k)*.071,.145+.097*sin(t*13.-k*1.3)+.032*cos(t*14.),progress);
                maskv+=mask(box(q/st-vec2(k*.098,0),vec2(.035,h),.034));
            }
        }
        if(key==2){
            float xx=(q.x-q.y*.48)/st;
            float v=mix(.162,.144,progress);
            xx+=progress*(.89-t*.078);
            float lane=abs(mod(xx+v*.5,v)-v*.5);
            float band=abs(q.y)-mix(.17,.56,progress);
            float bound=abs(xx)-mix(.24,3.,progress);
            maskv=mask(max(max(band,bound),lane-v*(.22+progress*.07)));
        }
        if(key==3){
            vec2 a=rot2(progress*(floor(b)+smooth5(.0,.85,fract(b)))*pi*.5)*q/st;
            float g=.111+.041*progress+.066*act;
            vec2 z=abs(a)-g;
            maskv=mask(box(z,vec2(.093+.025*progress),.023+.094*progress*(.5+.5*sin(6.28*t))));
        }
        if(key==4){
            float h=sin(16.8*q.x-progress*t*6.28);
            float y=q.y-(.11+progress*(.087+.039*sin(q.x*7.+t*9.))+.048*act)*h;
            maskv=mask(max(abs(y)-.033-.03*progress,abs(q.x)-.295-.29*progress));
            vec2 g=(uv-.5)*vec2(68.085,38.076);
            float pp=smooth5(13.28,13.966,t);
            vec2 k=floor(g)+.5;
            float val=sin(k.x*.183-t*7.)*6.+sin(k.x*.39+t*4.)*2.3;
            float high=(3.7+amp*6.)*(.52+.41*sin(k.x*.245+t*7.1))+(3.+1.9*sin(k.x*.51-t*9.));
            float guided=38.*(.11+.087+.039*sin(q.x*7.+t*9.)+.048*act)*h;
            float wave=(1.-smoothstep(-.5,.5,abs(k.y-mix(guided,val*.6,pp))-mix(2.4,high,pp)))*mix(1.,step(.51,mod(k.x+.1,2.)),pp);
            float fill=1.-smoothstep(.295,.51,length(fract(g)-.5));
            c=mix(bg,vec3(.074,.082,.079),pp);
            maskv=mix(maskv,wave*mix(1.,.19+fill*.93,pp)+fill*.032*pp,smoothstep(.0,.18,pp));
        }
        if(key==5){
            for(int i=-1;i<=1;i++){
                float n=float(i);
                vec2 center=vec2(n*.219*(1.+.17*progress),progress*.23*sin(10.*t+2.*n));
                maskv+=circle(q-center,.081+.032*progress+.038*act);
            }
        }
        if(key==6){
            float r=length(q)/st;
            maskv=ring(r-.19,.03+.022*progress);
            c=mix(bg,red,circle(q,.094+.03*progress));
        }
        if(key==7){
            vec2 h=q/st;
            h.x+=.008;
            float slide=progress*smooth5(.12,.76,fract(t*2.));
            h.x=mod(h.x+.51-slide*1.02,1.02)-.51;
            maskv=mask(max(-h.x-.105,h.x+abs(h.y)*1.51-.23));
        }
        c=mix(c,fg,min(1.,maskv));
    }
    float reflect=sin(pi*flip);
    c*=1.-.26*reflect;
    frag=vec4(c,edge*drive);
}
