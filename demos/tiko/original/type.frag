uniform sampler2D card;
uniform vec3 tint;
uniform float opacity,crop,shear;
uniform float reveal;
uniform int mode;
void main(){
    vec2 q=uv;
    q.x+=(.5-uv.y)*shear;
    if(q.y<crop||abs(q.x-.5)>.5||q.x>reveal)discard;
    float a=texture(card,vec2(q.x,1.-q.y)).r;
    vec3 c=tint;
    if(mode==1){
        vec2 g=q*vec2(264.,100.);
        float d=length(g-vec2(74,87));
        if(d<13.){c=red;a=1.;}
        if(length(g-vec2(255,10))<9.)c=red;
    }
    frag=vec4(c,a*opacity);
}
