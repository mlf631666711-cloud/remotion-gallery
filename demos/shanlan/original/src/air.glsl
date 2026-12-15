in vec2 uv;
uniform sampler2D scene;
out vec4 frag;
float coc(float d){
    return min(37.,abs(d-focal)*aperture*2.3*focal/max(d,1.))*screen.y/1080.;
}
vec3 focus(vec4 c){
    float circle=coc(c.a);
    if(circle<.85)return c.rgb;
    float level=max(0.,log2(circle*.26));
    vec3 s=c.rgb;
    float count=1.;
    int taps=circle>7.?37:17;

    float g=hash(gl_FragCoord.xy);
    vec2 inc=vec2(cos(g*6.2832),sin(g*6.2832));
    for(int i=0;i<taps;i++){
        float r=sqrt((float(i)+.5)/float(taps))*circle;
        inc=mat2(-.73737,.67549,-.67549,-.73737)*inc;
        vec2 st=uv+inc*r/screen;
        vec4 it=textureLod(scene,st,level);
        float k=(c.a-it.a);
        float w=k>.17 ? smoothstep(.13,.95,coc(it.a)/max(1.,r)) : 1.;
        if(k>.58&&c.a>focal) w*=1.-smoothstep(.55,1.1,k);
        s+=it.rgb*w; count+=w;
    }
    return s/count;
}
vec3 mountain(){
    vec2 st=uv;
    st.x+=.125*progress;

    float cloud=fbm(vec3(st*vec2(4.5,8.4),clock*.094))-.5;
    vec3 col=mix(vec3(.055,.063,.070),vec3(.156,.192,.194),smoothstep(.04,.81,st.y));
    col+=.061*cloud;
    for(int i=0;i<4;i++){
        float j=float(i);
        float k=fbm(vec3(2.8*st.x,6.*j,6.3))-.5;
        float peak=.337+j*.085+.41*k+.115*sin(st.x*7.4+j*1.91);
        peak+=.039*(fbm(vec3(st.x*36.,.0,j*3.1))-.5);
        float edge=smoothstep(-.016,.018,st.y-peak);
        vec3 layer=mix(vec3(.035,.045,.050),vec3(.009,.012,.014),j/3.);
        col=mix(col,layer,edge*(.66+.067*j));
        col+=vec3(.81,.86,.87)*(.017+.014*cloud)*exp(-sq((st.y-peak-.089-cloud*.136)/.14));
    }
    return col;
}
float cloudAt(vec3 p) {
    float h=p.y-1.592;
    float tt=clock-13.91;
    if(h<0.||h>2.94||h>tt*1.24)return 0.;
    float t=tt*.812;
    float w=.043+.131*h+.040*h*h;
    float b=1.03*h+.122*h*h;
    vec2 a=p.xz;
    a.x-=.093*h+.094*b*sin(1.37*t-2.84*h)+.121*b*sin(.84*t-1.1*h+.7);
    a.y-=.053*b*cos(1.79*t-2.16*h+.6);
    if(dot(a,a)>sq(w*3.3))return 0.;
    vec3 s=vec3(a.x,b-t,a.y);
    vec3 low=(rnd(s*4.38+vec3(t*.42,4.,0.))-.5);
    vec3 flow=(rnd(s*9.4+low*1.5-vec3(t*.6,0.,.3))-.5);
    vec2 dis=a+w*(low.xz*1.8+flow.xz*.91)*smoothstep(0.,.38,h);
    float n=fbm(s*17.+low*3.6+flow*1.57);
    float r=length(dis)/w;
    float crossSection=exp(-1.29*r*r);
    float veil=smoothstep(.22,.77,n+.21*low.y+.34*flow.y);
    float d=mix(.78,veil*1.28,smoothstep(.01,.25,h));
    float pulse=.90+.10*sin((t-b)*6.4)+.08*sin((t-b)*11.1);
    return d*crossSection/(w+.012)*pulse*.62*(1.-smoothstep(.17,2.34,h))*smoothstep(.0,.28,tt*1.24-h);
}
vec3 mist(vec3 original,vec3 v,float stop){
    if(shot<3||clock<13.91)return original;
    vec3 nearH=(vec3(-1.5,1.59,-1.38)-eye)/v;
    vec3 farH=(vec3(1.7,4.55,1.38)-eye)/v;
    vec3 lo=min(nearH,farH),hi=max(nearH,farH);
    float a=max(max(max(lo.x,lo.y),lo.z),0.);
    float b=min(min(min(hi.x,hi.y),hi.z),stop);
    if(b<=a)return original;
    float rho=0.;
    float p=a;
    float jitter=hash(gl_FragCoord.yx);
    for(int i=0;i<133;++i){
        if(p>=b)break;
        vec3 q=eye+p*v;
        float h=q.y-1.585;
        float dist=length(q.xz)-(.115+.34*h);
        float stepSize=clamp(.012+.020*h+.45*max(.0,dist),.01,.22);
        stepSize=min(b-p,stepSize);
        rho+=cloudAt(q+v*(stepSize*jitter))*stepSize;
        p+=stepSize;
    }
    vec3 white=shot==4?vec3(.71,.765,.79):vec3(1.19,1.16,1.08);
    return mix(original,white,1.-exp(-rho*(shot==3?.855:shot==4?.82:1.25)));
}
void main(){
    vec4 c=textureLod(scene,uv,0.);
    vec3 x=focus(c);
    if(shot==4 && c.a>focal+1.35 && uv.y<.735){
        x=mix(x,mountain(),(1.-smoothstep(.525,.728,uv.y))*smoothstep(focal+1.35,focal+1.97,c.a));
    }
    vec3 view=ray(uv);
    x=mist(x,view,c.a);
    frag=vec4(x,1.);
}
