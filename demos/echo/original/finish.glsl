uniform sampler2D composite;
out vec4 frag;
void main(){
 vec2 f=gl_FragCoord.xy/resolution;f.y=1.-f.y;
 vec3 c=texture(composite,f).xyz;
 vec2 dirn=f-.5;
 vec2 chroma=dirn*(dot(dirn,dirn)*.0019+.00045);
 vec3 glow=vec3(0.);
 for (int i=1;i<=4;i++){
   vec3 sample1=textureLod(composite,f,float(i)+1.).xyz;
   glow+=max(sample1-.59,vec3(0.));
 }
 c.r=mix(c.r,texture(composite,f+chroma).r,.42);
 c.b=mix(c.b,texture(composite,f-chroma).b,.56);
 c+=.024*glow;
 c*=1.003-.068*dot(dirn,dirn);
 float grain=hash(gl_FragCoord.xy+fract(b*323.)*137.)+hash(gl_FragCoord.yx*2.52+fract(b*154.)*253.)-1.;
 c+=grain*.020;
 frag=vec4(c,1);
}

