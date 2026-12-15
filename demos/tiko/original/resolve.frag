uniform sampler2D frame;
uniform sampler2D depth;
uniform float aperture;
uniform float focus;
void main(){
    vec2 px=1./vec2(textureSize(frame,0));
    vec2 q=vec2(uv.x,1.-uv.y);
    vec3 c=textureLod(frame,q,0.).xyz;
    float depthVal=(.5-textureLod(depth,q,0.).r)*24.;
    float blur=min(abs(depthVal-focus)*aperture,8.5);
    if(blur>.57){
        vec3 sum=c;
        float w=1.;
        vec2 offset=vec2(1.,0.);
        float lod=max(0.,log2(blur)-1.97);
        for(int i=0;i<23;i++){
            offset=mat2(-.73736888,.67549029,-.67549029,-.73736888)*offset;
            vec2 sampleUv=q+sqrt((float(i)+.5)/23.)*blur*offset*px;
            sum+=textureLod(frame,sampleUv,lod).rgb;
            w+=1.;
        }
        c=mix(c,sum/w,smoothstep(.57,1.5,blur));
    }
    vec3 wide=textureLod(frame,q,3.7).rgb;
    float emissive=max(0.,wide.g-wide.b-.23)*1.6;
    c+=vec3(.62,.93,.1)*emissive*.13;
    c+=max(wide.r-wide.g-.36,0.)*wide.r*vec3(.108,.026,.008);
    vec2 p=pos*vec2(.5625,1.);
    float v=dot(p,p);
    c*=1.006-.019*v*v*.69;
    c=(c-.48)*1.018+.48;
    float d=(hash(gl_FragCoord.xy+vec2(fract(t*7.123)*75.,t*5.435))-.5);
    float fine=hash(gl_FragCoord.xy*.09)-.5;
    c+=d*.016+fine*.007;
    frag=vec4(c,1.);
}
