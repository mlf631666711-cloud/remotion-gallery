#version 430
in vec3 position,normal;
in vec2 u;
in float mat,part;
uniform mat3 rot;
uniform vec3 pivot;
uniform vec2 center;
uniform float zoom,angle,dist;
uniform float push[8];
out vec3 loc,wnorm,lnorm,eye;
out vec2 uv;
flat out int id,idx;
void main(){
    id=int(mat);idx=int(part);
    vec3 p=position,n=normal;
    uv=u;loc=p;lnorm=n;
    if(idx>0&&idx<9&&id!=15) p.z-=push[idx-1]*.144;
    if(idx==9){
        vec2 c=vec2(2.394,1.224);
        mat2 r=mat2(cos(angle),sin(angle),-sin(angle),cos(angle));
        p.xy=c+r*(p.xy-c);
        n.xy=r*n.xy;
    }
    vec3 q=rot*(p-pivot);
    wnorm=rot*n; eye=vec3(0,0,dist)-q;
    float w=1.-q.z/dist;
    gl_Position=vec4((q.xy*zoom+center*w)*vec2(.5625,1.),-q.z/12.,w);
}
