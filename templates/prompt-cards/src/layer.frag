in vec2 local;
in vec2 pixel;
out vec4 outColor;
uniform vec4 bounds;
uniform vec2 screen;
uniform vec4 fx;  // gain, blur, opacity, sweep
uniform vec4 info; // masking edge, opening, index, shot time
uniform sampler2D tex;
uniform sampler2D movie;
uniform int kind;
float sat(float x){return clamp(x,0.,1.);}
float rect(vec2 xy,vec2 h,float radius){
 vec2 q=abs(xy)-h+radius;
 return length(max(q,vec2(0.)))+min(max(q.x,q.y),0.)-radius;
}
float ramp(float a,float b,float x){
 float u=sat((x-a)/(b-a));return u*u*(3.-2.*u);
}
vec3 blurred(vec2 uv,float blur){
 if(blur<.35)return texture(tex,uv).rgb;
 vec2 delta=blur*.64/bounds.zw;
 float l=log2(1.+blur*1.28);
 vec3 a=textureLod(tex,uv,l).rgb*2.;
 a+=textureLod(tex,uv+vec2(delta.x,delta.y),l).rgb;
 a+=textureLod(tex,uv+vec2(delta.x,-delta.y),l).rgb;
 a+=textureLod(tex,uv+vec2(-delta.x,delta.y),l).rgb;
 a+=textureLod(tex,uv-vec2(delta.x,delta.y),l).rgb;
 return a/6.;
}
void main(){
 vec2 h=bounds.zw*.5;
 vec2 uv=local/bounds.zw+.5;
 float aa=max(.65,fwidth(local.y)*.68);
 if(kind==0){
   // A broad, feathered studio key, with a cool bounce under the carousel.
   vec2 p=pixel/screen;
   float k=.78*p.x+.65*p.y;
   float key=exp(-4.35*(k-.07)*(k-.07)-1.4*(p.x-.38)*(p.x-.38));
   float softbox=exp(-18.*(k-.26)*(k-.26)-1.8*p.y*p.y);
   vec2 b=(p-vec2(1.04,1.24))*vec2(1.6,1.5);
   float bounce=exp(-dot(b,b)*1.9);
   vec3 c=vec3(.042,.043,.049);
   c+=vec3(.166,.154,.138)*key+vec3(.081,.071,.060)*softbox;
   c+=vec3(.124,.151,.176)*bounce;
   float grain=fract(52.982*fract(dot(floor(gl_FragCoord.xy),vec2(.06711056,.00583715))));
   c+=.017*(grain-.5);
   outColor=vec4(c,1.);return;
 }
 if(kind==3){
    vec4 htext=texture(tex,uv);
    float aa2=aa;
    vec2 pos=pixel-screen*vec2(.5,.917);
    float i=clamp(floor(pos.x/50.+4.),0.,7.);
    vec2 p=pos-vec2((i-3.5)*50.,0.);
    float bar=ramp(aa2,-aa2,rect(p,vec2(18.,3.),3.));
    vec3 barcolor=vec3(.263,.261,.254);
    if(abs(i-info.z)<.1)barcolor=mix(vec3(.57,.54,.49),vec3(.964,.885,.75),ramp(1.,-1.,p.x+18.-36.*info.w));
    outColor=mix(htext,vec4(barcolor,1.),bar);
    outColor.a*=info.x;
    return;
 }
 // Web and export share a single pre-typeset wordmark.
 if(kind==4){
   vec4 letter=texture(tex,uv);
   letter.a*=fx.z*(1.-smoothstep(-.07,.07,uv.x-info.w*1.16+.08));
   outColor=letter;return;
 }
 float fold=(kind==1?info.w:0.);
 float blur=fx.y;
 float radius=min((kind==1?.09:.046)*bounds.z,.45*bounds.w);
 float dist=rect(local,h,radius);
 if(fold>0.){
   // The paper edges become the three polygons of the original 44 x 38 symbol.
   float trim=info.x==1.?abs(local.y):(h.y+(info.x==0.?-local.y:local.y))*(9./7.);
   float tip=max(max(-local.x-h.x,abs(local.y)-h.y),.70*(local.x-h.x+trim));
   dist=mix(dist,tip,smoothstep(.78,1.,fold));
 }
 float edgeWidth=aa+blur*1.33;
 float coverage=ramp(edgeWidth,-edgeWidth,dist);
 float d=rect(local-vec2(0.,21.),h-2.,radius);
 float shadow=.28*exp(-.00106*max(d,0.)*max(d,0.))+.22*ramp(19.,-3.,d);
 if(fold>0.)shadow*=1.-smoothstep(.25,.92,fold);
 if(kind==1 && info.y>.01)shadow*=1.05;
 if(kind==2 && (pixel.x<info.x || pixel.y< -info.x))discard;
 if(coverage<.0001&&shadow<.001)discard;
 vec3 color=blurred(uv,blur);
 if(kind==2){
   bool vertical=bounds.z<860.;
   vec2 q=local+h-(vertical?vec2(448.,82.):vec2(675.,33.));
   vec2 vv=vertical?vec2(352.,198.):vec2(496.,279.);
   float hole=ramp(aa,-aa,rect(q-.5*vv,.5*vv,22.));
   if(hole>.00001)color=mix(color,texture(movie,q/vv).rgb,hole);

 }
 if(kind==1){
   float dl=uv.x+.46*uv.y-(fx.w*2.1-.29);
   float sweep=.15*exp(-42.*dl*dl)+.081*exp(-396.*dl*dl);
   float rim=ramp(-2.8,-.2,dist)*ramp(.45,.0,uv.y);
   color+=sweep*(.62+.38*(1.-uv.y))+.155*rim;
   color-=.058*ramp(-4.,0.,dist)*sat(uv.y+.15);
 }
 float luma=dot(color,vec3(.2126,.7152,.0722));
 color=mix(vec3(luma),color,.4+.6*fx.x);
 color=mix(vec3(.047,.045,.044),color,fx.x);
 if(fold>0.){
   float stripe=uv.x+.25*uv.y+.16*info.x-(info.y*2.3-.3);
   vec3 paper=mix(vec3(.996,.978,.936),vec3(.906,.835,.722),smoothstep(.75,.98,fold));
   paper+=vec3(.085,.11,.167)*exp(-18.*stripe*stripe);
   color=mix(color,paper,smoothstep(.12,.70,fold));
 }
 float alpha=coverage+shadow*(1.-coverage);
 outColor=vec4(color*coverage/max(alpha,.00001),alpha*fx.z);
}
