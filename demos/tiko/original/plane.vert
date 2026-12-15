#version 430
uniform vec2 center, size;
uniform float angle;
out vec2 uv,pos;
void main(){
    uv=vec2((gl_VertexID&1)!=0?1.:0.,(gl_VertexID&2)!=0?1.:0.);
    vec2 d=(uv-.5)*size;
    mat2 rot=mat2(cos(angle),sin(angle),-sin(angle),cos(angle));
    pos=rot*d+center;
    gl_Position=vec4(pos.x*.5625,pos.y,0,1);
}
