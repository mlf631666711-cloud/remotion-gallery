#version 430
layout(location=0) in vec3 pos;
layout(location=1) in vec3 normal;
layout(location=2) in float id;
layout(location=3) in float grp;
layout(location=4) in vec2 tc;

uniform mat4 VP;
uniform float dz[10];
uniform float spin;
uniform float time;
out vec3 P;
out vec3 N;
out vec3 local;
out vec2 uv;
flat out int mi;
flat out int part;

void main(){
   P=pos; N=normal; uv=tc;local=pos;
   part=int(grp+.01);mi=int(id+.01);
   float ang=spin;
   if(part==6){
       mat2 turn=mat2(cos(ang),sin(ang),-sin(ang),cos(ang));
       P.xy=turn*(pos.xy-vec2(0,11.5))+vec2(0,11.5);
       N.xy=turn*normal.xy;
   }
   if(part==7){
      float a=dz[part]*.59;mat2 rot=mat2(cos(a),sin(a),-sin(a),cos(a));
      vec2 c=sign(pos.xy)*vec2(19.6,32.7);
      P.xy=rot*(P.xy-c)+c;N.xy=rot*N.xy;
   }
   if(part==8) P.z+=dz[6];else P.z+=dz[part];
   gl_Position=VP*vec4(P,1.);
   // inside the jack we look directly into the exposed encoder
   if(time>5.0 && time<6.92 && part>=4 && part<=8 && dz[6]>20.) {
       float u=1.-smoothstep(6.27,6.92,time);
       P.z+=(175.+18.*float(part))*u;
       gl_Position=VP*vec4(P,1.);
   }
}
