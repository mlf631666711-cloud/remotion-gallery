in vec3 vertex,normal;
out vec3 P,N;
uniform float mirror;
void main(){
    vec3 q=vertex*vec3(1,mirror,1)-eye;
    float d=dot(q,forwardV);
    vec2 xy=projection.z*vec2(dot(q,rightV)*screen.y/screen.x,dot(q,upV))+projection.xy*d;
    gl_Position=vec4(xy.x,-xy.y,.998*d-.2,d);
    P=vertex;
    N=normal;
}
