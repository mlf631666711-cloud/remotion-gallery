in vec2 uv;
out vec4 finalColor;
uniform sampler2D film,title;
uniform float titles;
uniform float frameNumber;
vec3 develop(vec3 c){
    c=max(c,vec3(0.));
    c=clamp((c*(2.51*c+0.03))/(c*(2.43*c+.59)+.14),0.,1.);
    c=pow(c,vec3(.457));
    vec3 shadow=vec3(.022,.029,.028);
    c=shadow+c*(vec3(1.,.996,.981)-shadow);
    return mix(vec3(dot(c,vec3(.28,.62,.10))),c,.82);
}
void main(){
    vec2 st=uv-.5;
    vec3 a=textureLod(film,uv,0.).rgb;
    vec3 blur=textureLod(film,uv,4.3).rgb;
    vec3 wash=textureLod(film,uv,6.4).rgb;
    a=a*.952+.032*blur+.016*wash+.018*max(vec3(0.),blur-.56)*vec3(1.,.78,.52);
    a*=1.05-.47*dot(st,st);
    if(shot==0)a*=.58+.42*smoothstep(0.,1.66,clock);
    vec3 c=develop(a);
    if(titles>.001){
        vec4 type=texture(title,uv);
        c=mix(c,type.rgb,titles*type.a);
    }
    float fgrain=hash(gl_FragCoord.xy+vec2(mod(frameNumber*17.,173.),mod(frameNumber*13.,235.)))-.5;
    float fleck=hash(gl_FragCoord.xy*.134)-.5;
    c+=.013*fgrain+.006*fleck;
    finalColor=vec4(clamp(c,.0,1.),1.);
}
