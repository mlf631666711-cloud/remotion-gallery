in vec3 vpos,vn,base;
in vec2 tex;
in vec4 params;
flat in int item;
layout(location=0) out vec4 color;
layout(location=1) out vec4 norm;
float neon(float x,float m,float w,float soft){return s(w+soft,w-soft,abs(x-m));}
vec3 env(vec3 r,vec3 p,float rough){
 r=normalize(r);
 r.xy=rot(-.34)*r.xy;
 r.y+=.104*sin(r.x*4.2+p.y*3.24)+.23*r.z+.063*sin(6.*p.x+3.*r.z);
 float y=r.y;
 float t=.037+rough;
 vec3 backdrop=mix(vec3(.136,.157,.211),vec3(.771,.799,.849),s(-.19,.94,y));
 vec3 c=mix(vec3(.505,.518,.541),backdrop,s(.13,.93,y+.17));
 c*=.75+.25*cos(5.*r.x+2.2*y);
 c=mix(c,vec3(.029,.038,.058),s(.04+t,-.036-t,y));
 c=mix(c,vec3(.63,.668,.79),s(-.1,-.96,y));
 vec3 lab=vec3(.977,.97,.964);
 c=mix(c,lab*1.21,neon(y,.22,.108,t)*s(.89,.58,r.x));
 c=mix(c,lab*1.27,neon(y,.49,.021,t*.45));
 c=mix(c,vec3(.048,.057,.083),neon(y,.77,.067,t*.9)*s(.44,.2,r.z));
 c=mix(c,lab*1.28,neon(y,-.38,.034,t*.64)*s(-.84,-.38,r.z));
 c+=vec3(.36,.37,.38)*neon(y,.86,.21,t)*s(-.24,.18,r.z);
 c=mix(c,lab*1.36,neon(r.x+.16*y,-.827,.066,t)*s(-.51,-.42,y)*s(.3,.26,y));
 float cool=s(12.,14.5,b)*s(30.6,27.,b);
 c=mix(c,vec3(.057,.151,.975),s(.02,-.52,r.z)*s(.02,-.68,y)*cool*.96);
 c=mix(c,vec3(.09,.17,.93),s(-.68,-.91,y)*cool*.87);
 c=mix(c,verm,s(-.28,-.9,y)*s(31.,35.,b)*s(49.,44.,b)*.55);
 return c;
}
void main(){
 vec3 n=normalize(vn),l=normalize(vec3(-.51,.845,.63));
 vec3 V=normalize(vec3(0.,0.,cam())-vpos);
 if(dot(n,V)<0.) n=-n;
 float ndv=sat(dot(n,V));
 vec3 r=reflect(-V,n);
 vec3 albedo=base;
 float metal=params.x, gloss=params.y,shadow=1.;
 float ao=params.z;
 vec3 face=albedo;
 float pat=0.;
 if(kind==1){
   float d=tex.x;
   float t=b-d*.488;
   if(t<1.921)discard;
   float amount=s(1.921,2.053,t);
   float f=d*2.779-(b-2.)*.612;
   float val=fract(f);
   float a=min(.2,max(.003,fwidth(f)*.54));
   float wid=.22+.12*sin(d*3.-b*1.53);
   float lines=neon(val,.55,wid,a);
   float thin=neon(val,.089,.024,a);
   float cap=1.-s(.198,.202,d);
   float wave=s(2.018,2.11,t);
   float z=tex.y;
   float acc=s(3.16,3.64,b)*s(6.96,6.5,b);
   float trim=s(.91,.895,abs(d-.07*b))*s(.48,.49,abs(d-.07*b));
   albedo=mix(warm,ink,max(cap,max(lines,thin))*wave);
   albedo=mix(albedo,verm,thin*trim*acc);
   shadow=1.-.66*exp(-sq(d/(.26+bounce(b)*.39)))/(1.+bounce(b)*2.);
   shadow*=1.-.145*sat(-z*9.);
   gloss=.38*(1.-lines);
   pat=amount;
 }
 if(kind==2){
   float f=tex.x;
   float x=cos(tex.y*TAU);x=sign(x)*pow(abs(x),1.-.82*s(25.24,27.64,b));
   float t=s(24.39,26.59,b+.41*sin(TAU*f*3.));
   metal=1.-t;
   float a=clamp(fwidth(x)*.41,.001,.2);
   float stripe=s(-a,a,sin(x*5.*PI+1.1*b)*.066);
   albedo=mix(chalk,ink,stripe);
   albedo=mix(albedo,verm,s(.839-a,.839+a,abs(x)));
   float pulse=fract(f*3.+.372*b);
   albedo=mix(albedo,verm,neon(pulse,.5,.026,.003)*s(26.,26.36,b));
   albedo=mix(albedo,chalk,s(28.72,30.63,b));
   gloss=mix(.81,.68,s(28.,30.,b));
 }
 if(kind==3) {
   float x=tex.x;
   float aa=clamp(fwidth(x)*.63,.002,.28);
   float outline=neon(x,.135,.023,aa);
   if(item%4==0||item%4==2) albedo=mix(albedo,mix(ink,chalk,float(albedo.x<.3)),outline*s(32.,34.,b)*s(52.,50.,b));
 }
 float key=dot(n,l);
 float fres=pow(1.-ndv,4.);
 float diffuse=.348+.652*pow(sat(key*.59+.51),.76)+.097*max(dot(n,normalize(vec3(.67,.32,.6))),0.);
 diffuse+=.125*pow(1.-ndv,2.);
 diffuse*=1.022;
 if(kind==0 && (b<2.||b>59.)) diffuse=mix(1.,diffuse,.54+.46*s(.12,1.47,b)*s(62.4,59.,b));
 vec3 spec=vec3(1.,.985,.94)*(.153*pow(sat(dot(l,r)),12.)+.306*pow(sat(dot(l,r)),141.));
 vec3 strip=normalize(vec3(.62,.28,-.68));
 spec+=vec3(.83,.898,1.)*.395*neon(dot(r,strip),1.,.051,.048);
 spec+=vec3(.62,.72,.95)*(.22*pow(sat(dot(r,normalize(vec3(-.57,-.37,-.69)))),15.));
 spec+=.17*fres+.038*vec3(.87,.94,1.)*pow(sat(r.y),3.);
 if(kind==0) {
   float top=neon(r.y-.1*r.x,.672,.171,.082)*neon(r.x+.04*r.y,-.38,.288,.058)*s(.01,.19,r.z);
   spec+=vec3(.177,.169,.165)*top;
 }
 vec3 lit=(albedo*diffuse+spec*gloss);
 if(kind==1) {
    lit=mix(warm,lit,s(2.,2.96,b));
    lit=mix(lit,albedo,s(2.99,2.,b));
    lit=mix(warm,lit,pat);
 }
 if(metal>.0001){
   vec3 refl=env(r,vpos,.013);
   if(kind==2){
     float a=TAU*tex.x;
     float d=sin(3.*a+b*1.4)+.41*cos(11.*a);
     refl*=.91+.11*s(-.82,.36,d);
     refl+=.14*pow(max(0.,key),6.);
   }
   lit=mix(lit,refl,metal);
 }
 if(kind==0 && b>=8. && b<16.) {
    float occ=s(8.2,10.3,b)*s(15.55,13.45,b);
    lit*=1.-occ*.28*(1.-ndv);
 }
 lit*=shadow*ao;
 if(kind==3)lit+=vec3(.034)*(1.-ao);
 color=vec4(lit,1);
 norm=vec4(n,vpos.z);
}

