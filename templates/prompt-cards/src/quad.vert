in vec2 vertex;
uniform vec4 bounds;
uniform vec2 screen;
uniform float angle;
uniform float pad;
out vec2 local;
out vec2 pixel;
void main(){
 vec2 h=bounds.zw*.5;
 local=vertex*(h+pad);
 vec2 x=vec2(cos(angle),sin(angle));
 vec2 y=vec2(-x.y,x.x);
 pixel=bounds.xy+local.x*x+local.y*y;
 gl_Position=vec4((pixel*2./screen-1.)*vec2(1.,SIGN_Y),0.,1.);
}
