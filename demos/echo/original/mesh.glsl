layout(location=0) in vec2 uv;
uniform int countX, offsetY;
out vec3 vpos,vn,base;
out vec2 tex;
out vec4 params;
flat out int item;
vec3 world;
vec3 norm;
void finish(){
 vpos=world;
 vn=norm;
 float w=1.-world.z/cam();
 gl_Position=vec4(world.xy/vec2(ar,1)+2.*jitter/resolution*w,1.012*w-.16,w);
}
vec3 curve(float f){
 float a=f*TAU;
 float m=s(17.53,20.06,b);
 float unwind=q(26.28,29.13,b);
 float e=1.-unwind;
 float lift=q(16.,18.25,b);
 float tw=1.3+.52*sin(b*2.);
 vec3 wave=vec3(f*4.54,.302*sin(a*1.5+(b-14.)*3.44),.42*cos(a*1.5+(b-14.)*3.44));
 wave.xy=rot(.15*sin((b-16.)*3.5))*wave.xy;
 vec3 loop=vec3(.79*sin(a),-.624*cos(a),.36*sin(3.*a+b*1.76));
 vec3 knot=vec3(1.12*sin(a)+2.*sin(2.*a),1.12*cos(a)-2.*cos(2.*a),-1.27*sin(3.*a));
 knot*=.239+.015*cos(PI*b)*s(21.9,23.65,b)*s(26.,24.,b);
 vec3 point=mix(loop,knot,m);
 point=mix(point,vec3(.715*sin(a),.715*cos(a),-.69*sin(a*3.)*(1.-unwind)),unwind);
 float tilt=.37*sin((b-18.)*1.36)+1.32*q(19.6,22.7,b)-1.4*q(21.8,23.28,b)+.49*q(24.23,25.52,b);
 vec3 ang=vec3(tilt*e,.42*sin(b*1.33)*e+PI*q(22.87,26.53,b),
              -.46*(b-18.)-1.44*q(20.,22.8,b)-2.1*q(26.9,30.2,b));
 point=spin(point,ang);
 point*=1.+.168*hit(19.16,1.99,b)+.208*hit(24.17,1.98,b)+.712*bell(b-27.41,.767);
 return mix(wave,point,lift);
}
vec3 sphereNormal(vec2 h){
 float theta=TAU*h.x, phi=PI*(h.y-.5);return vec3(dir(theta)*cos(phi),sin(phi));
}
void orbs(){
 norm=sphereNormal(uv);
 float r;vec3 cen;
 base=verm;params=vec4(0.,.65,1.,0.);
 vec3 scl=vec3(1.);
 if (b<8.){
  cen=object0(b);r=lens(b);
  float e=pinch(b);
  scl=vec3(1.-.68*e,1.+e,1.);
  params.y=.26+.58*s(.12,2.,b);
 }else if(b<15.999999){
  int i=gl_InstanceID%countX-countX/2, j=gl_InstanceID/countX-offsetY;
  int id=abs(i)+abs(j);
  vec2 ij=vec2(i,j);
  float l=length(ij);
  float u=b-l*.075;
  float w=sin(1.13*l-5.*(b-9.));
  float drift=s(8.55,10.05,b)*s(14.58,12.9,b);
  float angle=-.32*s(8.,10.2,b)+1.26*q(9.8,13.32,b)-.94*q(13.4,15.8,b);
  float size=lens(b)*(1.+1.91*hit(10.28,3.81,b));
  float rise=s(13.43,15.51,b);
  r=mix(size,4.54/65.*.432,rise);
  vec3 field=vec3(ij*size*2.04,.139*w*drift);
  field.z+=drift*(.109*sin(ij.y*.78+ij.x*.26+b*3.5)+.4*hit(11.4,2.,b));
  field.yz=rot(.462*sin((b-8.95)*1.28)*drift)*field.yz;
  field.xy=rot(angle)*field.xy;
  
  cen=mix(field,vec3(ij*(4.54/65.),0.),rise);
  float phase=ij.x/65.*TAU*1.5+(b-14.)*3.44;
  cen+=rise*vec3(0.,.302*sin(phase),.42*cos(phase));
  cen.xy=rot(rise*.15*sin((b-16.)*3.5))*cen.xy;
  if (j!=0){
    float h=s(13.54,15.76,b+.028*float(i)-abs(ij.y)*.020);
    r*=1.-h;
    cen.y+=sign(ij.y)*1.6*h;
  }
  float ring=mod(floor(l*1.02+.52),5.);
  vec3 tone=(ring==1.||ring==2.)?chalk:ink;
  if(ring==4.) tone=verm;
  if(id==0)tone=verm;
  float reveal=s(8.67,9.34,u);
  base=mix(verm,tone,reveal);
  float check=s(10.9,11.43,b+ij.x*.091+ij.y*.053);
  vec3 tone2=mod(ij.x+ij.y,2.)==0.?blue:chalk;
  float metal=float(mod(ij.x+ij.y,4.)==0.);
  base=mix(base,tone2,check);
  float flash=s(12.4,12.91,u);
  base=mix(base,mod(ij.y,3.)==0.?chalk:blue,flash);
  params.x=metal*check*(1.-flash);
  params.y=.84;
  float end=s(13.8,15.76,b);
  base=mix(base,i==0?verm:chalk,end);
  params.x=mix(params.x,float(i%4==2||i%4== -2),end);
  params.z=1.-.17*drift;
 }else if(b<32.){
  int i=gl_InstanceID-32;
  float f=float(i)/65.;
  cen=curve(f);
  r=.03017+.022*s(16.,18.12,b)-.007*s(18.,19.24,b);
  r+=.018*s(19.14,20.42,b)+.011*bell(b-17.-f*1.62,.27);
  r*=1.-s(21.25,22.26,b-.41*sin(TAU*f*3.));
  float stripe=s(17.52,18.51,b+f*1.32);
  base=i==0?verm:chalk;
  params.x=max(float(abs(i)%4==2),s(18.9,21.,b+.65*sin(3.*TAU*f)));
  params.y=.84;
  base=mix(base,verm,float((i+32)%13<=1)*stripe);
 }else{
  float t=b;
  r=endSize(t)*outc(51.85,54.1,t);
  cen=vec3(endPos(t),0.);
  float e=-.132*bell(t-58.25,.112)-.078*bell(t-60.25,.08)-.036*bell(t-61.25,.083);
  scl=vec3(1.-.68*e,1.+e,1.);
  params.y=.82-.56*s(59.4,62.7,t);
 }
 world=cen+r*norm*scl;
 norm/=scl;
}
vec3 ringPoint(float a,float r,float z){
 vec3 n=planeNormal(b);
 vec3 e=normalize(cross(n,vec3(0.,1.,0.)));
 vec3 v=cross(n,e);
 return planeOffset(b)+(e*cos(a)+v*sin(a))*r+n*z;
}
float ripple(float r){
 float v=b-r*.488;
 return s(1.92,2.79,v)*(.087*sin(17.5*r-b*3.9)+.037*sin(10.4*r-b*5.6))+
   .096*bell(v-2.13,.158)+.064*bell(v-4.13,.149)+.045*bell(v-5.62,.14);
}
void ripples(){
 float a=uv.x*TAU;
 float r=uv.y*min(6.98,max(.01,(b-1.921)/.488));
 float z=ripple(r);
 world=ringPoint(a,r,z);
 norm=planeNormal(b)-(ringPoint(a,1.,0.)-planeOffset(b))*((ripple(r+.001)-ripple(r-.001))*500.);
 base=warm;
 tex=vec2(r,z);
 params=vec4(0.,.29,1.,0.);
}
vec3 cable(vec2 h){
 float f=h.x-.5;
 float a=h.y*TAU;
 vec3 p=curve(f);
 vec3 t=normalize(curve(f+.0003)-curve(f-.0003));
 vec3 right=normalize(cross(t,vec3(.0,.0,1.)));
 vec3 up=cross(right,t);
 float flatten=q(24.6,27.65,b);
 float stop=q(28.26,30.73,b);
 float twist=(.94*(b-24.)+1.04*sin(f*TAU*3.+b)+.54*cos(f*TAU*2.-b*1.48))*flatten*(1.-stop);
 vec2 circ=dir(a);
 float shape=.82*s(25.24,27.64,b);
 vec2 crossProfile=sign(circ)*pow(max(abs(circ),vec2(.000001)),vec2(1.-shape));
 float r=.131*q(20.12,22.43,b+.41*sin(f*TAU*3.+.67*b));
 r+=.023*hit(22.55,2.47,b);
 vec2 d=mix(vec2(r),vec2(.216,.028),flatten);
 d=mix(d,vec2(.116,.037),stop);
 vec2 off=rot(twist)*(d*crossProfile);
 return p+right*off.x+up*off.y;
}
void tube(){
 world=cable(uv);
 vec3 e=cable(uv+vec2(.00017,0))-cable(uv-vec2(.00017,0));
 vec3 f=cable(uv+vec2(0,.00051))-cable(uv-vec2(0,.00051));
 norm=normalize(cross(f,e));
 tex=vec2(uv.x,uv.y);
 base=chalk;
 params=vec4(1.,.85,1.,0.);
}

// Extruded, bevelled annuli. The same geometry remains on screen through the flight and the fan.
void frames(){
 int id=gl_InstanceID;item=id;
 float i=float(id);
 float fly=1.7*q(30.7,32.1,b)+9.*s(31.81,34.15,b)+6.*s(34.,35.92,b)+11.*s(35.,37.85,b)+12.3*s(37.5,40.61,b);
 fly=fly*.78; float j=i-fly;
 float n=i-26.;
 float h=1.-n/35.;
 float cen=h-.5;
 float open=q(40.,43.,b);
 float bend=q(44.21,48.84,b);
 float fan=s(47.34,50.14,b);
 float d=s(30.78,33.18,b);
 float rate=.184+.017*sin(j*.55+(b-32.)*2.81)*s(32.,34.,b)*s(39.81,37.,b);
 
 float R=.831*exp(-j*rate);
 float visibility=1.;
 if(id>0) visibility=outc(30.775+.103*sqrt(i),31.86+.127*sqrt(i),b);
 if (id<26) R*=exp(4.32*s(39.81,41.25,b));
 if (id>61) visibility*=1.-s(39.47,40.41,b);
 R*=visibility;
 float vanish=q(53.14,55.94,b-.26*sin(h*TAU));
 float shrink=1.-vanish;
 float radius=mix(.466,.321,bend)+.052*hit(43.,2.72,b)+.046*hit(50.,2.73,b);
 R=mix(R,radius*visibility,open)*shrink; if(id<26&&b>41.17) R=0.;
 if(R<.00018||j< -12.){
    norm=vec3(0,0,1);world=vec3(0.,0.,-200.);return;
 }
 float roll=1.31*s(31.,34.26,b)-.59*s(34.,35.29,b)+1.65*q(35.1,37.62,b)-1.84*q(37.72,40.77,b);
 float swirl=roll+(.177+.097*sin(b*1.53+.05*j))*j*d;
 swirl+=.26*sin(.43*j+b*2.45)*s(32.4,34.,b);
 float echo=sin(h*TAU*1.5-b*2.12);
 float morph=s(30.77,32.82,b+.053*i);
 float hole=mix(.72082,.775+.066*cos(i*.88+b*2.),morph);
 hole=mix(hole,.17+.24*(.5+.5*echo),open);
 hole=mix(hole,.062,fan);
 float outer=mix(1.,.237,morph);
 outer=mix(outer,.128,bend);
 float inner=mix(1.,.176,morph);
 inner=mix(inner,.105,bend);
 float thick=mix(.0445,.040,morph);
 thick=mix(thick,.035,open);
 thick=mix(thick,.019,fan);
 float bevel=min(.016,thick*.67);
 float a=uv.x*4.;
 float t=fract(a);
 float quarter=floor(a)*PI*.5;
 float corner=.5*PI*sat(t*2.-1.);
 vec2 edge=dir(corner);
 vec2 center=vec2(1.,sat(2.*t)*2.-1.);
 float k=uv.y*8.;
 float angle=.5*PI*(floor(k*.5)+min(1.,mod(k,2.)));
 vec2 section=dir(angle);
 float axial=k<1.?1.:k<2.?2.-k:k<5.?0.:k<6.?k-5.:1.;
 float fz=k<3.?1.:k<4.?7.-k*2.:k<7.?-1.:k*2.-15.;
 float margin=mix(hole,1.,axial);
 float roundness=margin*mix(inner,outer,axial);
 vec2 xy=rot(quarter)*(center*(margin-roundness)+edge*(roundness+bevel*(section.x-(axial*2.-1.))));
 vec3 pos=vec3(xy, fz*(thick-bevel)+bevel*section.y);
 norm=vec3(rot(quarter)*edge*section.x,section.y);
 tex=vec2(axial,uv.x);
 vec2 pan=(.082*sin(.38*j+b*1.27)*vec2(1.,.57)+vec2(.114*sin(b*2.11),.075*cos(b*2.11)))*s(31.,33.,b)*s(40.78,39.15,b);
 vec3 p1=vec3(pan*min(1.,R*3.),-.083*j);
 vec3 spread=vec3(.0);
 float gap=1.806+.315*sin((b-42.)*2.26)+.26*s(44.,45.87,b);
 float arc=bend*TAU*35./36.;
 float ringAng=arc*cen;
 float rad=gap/max(.0001,arc);
 rad=mix(rad,.523+.056*sin((b-48.)*2.29),bend);
 spread.z=(arc<.0001?cen*gap:rad*sin(ringAng));
 spread.x=rad*(cos(ringAng)-1.)+bend*(.523+.056*sin((b-48.)*2.29));
 spread.y=.105*echo*s(41.,43.,b)*(1.-bend);
 float spiral=(1.-bend)*(.7+.51*sin(1.65*b)+cen*(2.28+1.86*sin(b*1.46)));
 float petalTwist=.74*(b-48.)+.21*sin(2.31*b+4.*ringAng);
 float pRoll=mix(spiral,petalTwist,bend);
 float tip=fan*(.32+.11*sin(2.*b+3.*ringAng));
 tip+=.502*q(51.21,53.22,b+.17*cos(2.*ringAng))-.53*q(53.44,55.,b);
 float tilt=mix(.278*sin(1.37*b),PI*.5+.44*cos(b*1.56),bend);
 tilt=mix(tilt,PI*.5-.103*sin(b*1.97),fan);
 float turn=mix(1.19+.48*sin(1.11*b),.63*cos(1.63*b),bend);
 float bank=mix(.28*sin(1.35*b)-.226,-.85*(b-47.)-1.68*q(50.,52.,b),bend);
 float rz=mix(swirl,pRoll,open);
 pos.xy=rot(rz)*pos.xy;norm.xy=rot(rz)*norm.xy;
 float incline=mix(.37,.94,q(48.3,50.27,b))*bend+.25*sin(b*2.+ringAng*3.)*fan-.41*q(51.,53.78,b); pos.yz=rot(incline)*pos.yz;norm.yz=rot(incline)*norm.yz;pos.xz=rot(ringAng+tip)*pos.xz;norm.xz=rot(ringAng+tip)*norm.xz;
 vec3 ang=vec3(tilt,turn,bank)*open;
 vec3 wpos=mix(p1,spread*shrink,open)+R*pos;
 wpos.xz=rot(ang.y)*wpos.xz;wpos.yz=rot(ang.x)*wpos.yz;wpos.xy=rot(ang.z)*wpos.xy;
 norm.xz=rot(ang.y)*norm.xz;norm.yz=rot(ang.x)*norm.yz;norm.xy=rot(ang.z)*norm.xy;
 world=wpos;
 base=chalk;
 float red=s(33.5,34.,b+.072*j);
 float cobalt=s(35.51,36.22,b+.071*j);
 float mono=s(37.6,38.46,b+.048*j);
 float band=mod(i,5.);
 if(band==1.||band==2.)base=mix(base,verm,red);
 if(band==4.||band==3.)base=mix(base,blue,cobalt);
 if(band==0.)base=mix(base,ink,.93*morph);
 if(id==0)base=chalk;
 vec3 tone=(id%8==1||id%8==2)?verm:(id%8==4?ink:chalk);
 base=mix(base,tone,mono);
 vec3 last=(id%6==0||id%6==1)?ink:chalk;
 base=mix(base,last,s(45.65,47.1,b-.58*cen));
 float metal=float(id%5==3)*s(31.06,32.,b)*s(46.78,44.64,b);
 float light=mix(exp(-max(j,0.)*.064),.928,open); light*=1.-.49*bend*(1.-s(.08,.98,length(xy)));
 params=vec4(metal,.68,light,0.);
}
void main(){
 item=0;tex=vec2(0.);params=vec4(0.,.44,1.,0.);
 if(kind==0) orbs();
 if(kind==1) ripples();
 if(kind==2) tube();
 if(kind==3) frames();
 finish();
}




