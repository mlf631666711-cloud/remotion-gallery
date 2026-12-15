layout(location=0) out vec4 color;
layout(location=1) out vec4 norm;
float box(vec2 p,vec2 r){vec2 a=abs(p)-r;return max(a.x,a.y);}
float glyph(vec2 p,int i){
 float h=.345;
 if(i==0) return min(min(box(p+vec2(.179,0.),vec2(.105,h)),box(vec2(p.x,abs(p.y)-.256),vec2(.284,.089))),box(p+vec2(.021,0.),vec2(.263,.078)));
 if(i==1) {
   float r=length(p*vec2(.971,1));
   return max(max(r-.356,.15-r),min(p.x-.05,.085-abs(p.y)));
 }
 if(i==2) return min(box(vec2(abs(p.x)-.211,p.y),vec2(.11,h)),box(p,vec2(.225,.094)));
 return length(p)-h;
}
float letterX(int i){return i==0?-1.084:i==1?-.393:i==2?.326:1.023;}
vec3 title(vec3 c,vec2 p,float aa){
 if(b<2.28){
  for(int i=0;i<3;i++){
    float t=b-.135*float(2-i);
    float f=s(.35,1.64,t);
    vec2 v=p-vec2(letterX(i)+.67*f,-2.05*f+.07*hit(.19,.47,t));
    v.y-=.95*f*v.x;
    v.y/=(1.+.67*sin(f*PI)-.18*bell(t-.15,.117));
    v.x/=(1.-.64*f+.045*bell(t-.15,.117));
    float d=glyph(v,i);
    c=mix(c,ink,s(aa,-aa,d));
  }
  for(int j=9;j>0;j--){
   float k=float(j)/10.;
   float t=b-.64*k;
   float r=lens(t)*(1.-.92*k)*s(.18,.7,t)*s(2.23,1.93,b);
   if(r>0.) {
     float d=length(p-toss(t))-r;
     c=mix(c,mix(ink,verm,1.-s(.45,.92,k)),s(aa,-aa,max(d,-d-.017-.011*(1.-k))));
   }
  }
 }else if(b>55.7){
  for(int i=0;i<4;i++){
   float t=b-.265*float(i);
   float a=s(55.78,57.98,t);
   float phase=pow(1.-a,2.)*3.8+.18*(1.-a);
   vec2 v=p-vec2(letterX(i),0);
   v.y-=.09*sin(v.x*5.+t*3.)*s(61.,58.3,t)*a;
   v.x-=.236*phase*p.y;
   float stepY=.719;
   float j=floor(v.y/stepY+.5+phase);
   v.y+=stepY*(phase-j);
   v.y/=1.-.14*bell(t-58.24,.115)+.055*bell(t-58.52,.22);
   float d=glyph(v,i);
   float f=s(55.9,57.25,t+.13*j);
   float g=1.-s(58.12,59.36,t-.26*abs(j)+.036*j);
   vec3 col=ink;
   if(abs(j)>.2) {
     f*=g;
     if(abs(j)>1.5) d=abs(d)-.009;
   }
   if(i==3){d=abs(d)-.009; f*=s(58.65,57.38,t);}
   d+=.35*(1.-f);
   c=mix(c,col,s(aa,-aa,d));
  }
 }
 return c;
}
void main(){
 vec2 p=(2.*(gl_FragCoord.xy-jitter)-resolution)/resolution.y;
 float aa=1.13/resolution.y;
 vec3 paper=warm*(1.+.032*p.y-.015*p.x-.027*dot(p,p));
 vec3 c=paper;
 if(b<8.){
  c=title(c,p,aa);
  vec3 loc=object0(b);
  float radius=lens(b);
  c*=1.-.14*bell(length((p-loc.xy+vec2(-.027,.055))*vec2(1.,1.04)),radius*1.03)*s(2.1,1.85,b);
 } else if(b<32.){
  vec3 ultr=blue*(.84+.154*p.y-.06*p.x-.045*dot(p,p)) + vec3(.021,.039,.053)*bell(length(p-vec2(-.65,.5)),1.04);
  c=mix(verm*(.86+.085*p.y-.022*dot(p,p)),ultr,s(11.52,14.57,b+.56*p.x-.28*p.y));
  c=mix(c,vec3(.041,.041,.049),s(28.3,31.65,b-.26*p.y));
 }else{
  c=vec3(.041,.041,.049);
  vec3 red=verm*(.954+.053*p.y-.023*dot(p,p));
  c=mix(c,red,s(46.1,48.85,b-.71*length(p)));
  if(b>53.){
    float r=2.37*pow(1.-s(53.58,56.,b),1.09);
    c=mix(title(paper,p,aa),c,s(aa,-aa,length(p)-r));
    if(b>56.){
      vec2 v=p-endPos(b);
      c*=1.-.14*bell(length((v+vec2(-.027,.055))*vec2(1.,1.04)),endSize(b)*1.03);
    }
  }
 }
 color=vec4(c,1);norm=vec4(0.,0.,0.,-16.);
}

