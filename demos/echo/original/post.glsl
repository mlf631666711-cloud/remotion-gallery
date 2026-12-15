uniform sampler2D diffuseMap;
uniform sampler2D aux;
uniform float weight;
out vec4 frag;
void main(){
 vec2 f=gl_FragCoord.xy/resolution;
 vec3 col=texture(diffuseMap,f).rgb;
 vec4 obj=texture(aux,f);
 if(obj.w> -13.){
   vec2 xy=(f*2.-1.)*vec2(ar,1);
   vec3 pos=vec3(xy*(1.-obj.w/cam()),obj.w);
   float ang=hash(gl_FragCoord.xy+91.*jitter)*TAU;
   vec2 pattern=dir(ang);
   float r=.285;
   if(b<8.) r=.42;
   if(b>8.&&b<22.)r=.125;
   float ob=0.;
   for(int i=0;i<18;i++){
     float f0=(float(i)+.7)/18.;
     vec2 delta=(.004+r*f0*f0)*pattern;
     vec2 tc=f+delta*.5/vec2(ar,1);
     float z=texture(aux,tc).w;
     vec3 dis=vec3((xy+delta)*(1.-z/cam()),z)-pos;
     float l2=dot(dis,dis);
     float lam=max(dot(obj.xyz,dis)*inversesqrt(max(l2,.0000001))-.065,0.);
     ob+=lam/(1.+17.*l2/(r*r));
     pattern=mat2(-.737,.675,-.675,-.737)*pattern;
   }
   col*=exp(-ob*(.196+.123*s(39.,42.,b)*s(56.,52.,b)));
 }
 frag=vec4(col*weight,weight);
}

