// The film and browser use the same parametric surfaces. The browser adds an orbit transform.
import * as T from 'three';
import commonGL from '../original/common.glsl';
import meshGL from '../original/mesh.glsl';
import lightGL from '../original/light.glsl';
import bgGL from '../original/bg.glsl';
import postGL from '../original/post.glsl';
import finishGL from '../original/finish.glsl';

const head = 'precision highp float;\nprecision highp int;\n';
const parameters = `
uniform vec2 orbit;
uniform float sizeGain, deformation, zoom;
uniform int surfaceMode;
uniform bool wires;
`;
const common = head + commonGL + parameters;
function patch(source, a, b) {
  if (!source.includes(a)) throw Error('GLSL patch is out of sync with the original: '+a);
  return source.replace(a, b);
}
let vertex = patch(meshGL, 'vpos=world;', `
 if(world.z>-100.){
   world.xy += vec2(.075,-.085)*deformation*world.z;
   world.xz=rot(orbit.x)*world.xz; norm.xz=rot(orbit.x)*norm.xz;
   world.yz=rot(orbit.y)*world.yz; norm.yz=rot(orbit.y)*norm.yz;
 }
 vpos=world;`);
vertex=patch(vertex,'world.xy/vec2(ar,1)','zoom*world.xy/vec2(ar,1)');
vertex=patch(vertex,'world=cen+r*norm*scl;',`
 if(b>8. && b<22.68)cen.z+=deformation*.46*sin(cen.x*4.+b);
 vec3 stretch=vec3(1.+deformation*.24,1.-deformation*.18,1.);
 world=cen+sizeGain*r*norm*scl*stretch;norm/=stretch;`);
vertex=patch(vertex,'float z=ripple(r);','float z=ripple(r)*sizeGain;');
vertex=patch(vertex,'*500.);','*500.*sizeGain);');
vertex=patch(vertex,'point=spin(point,ang);',`
 point.xy*=vec2(1.+.27*deformation,1.-.22*deformation);
 point.z+=.225*deformation*sin(a*3.+b*.21);
 point=spin(point,ang);`);
vertex=patch(vertex,'vec2 off=rot(twist)*(d*crossProfile);','vec2 off=rot(twist+deformation*1.8*sin(TAU*f*3.+b))*(d*sizeGain*crossProfile);');
vertex=patch(vertex,'float rz=mix(swirl,pRoll,open);','float rz=mix(swirl,pRoll,open)+deformation*.9*sin(.31*i+b);');
vertex=patch(vertex,'+R*pos;', '+R*pos*sizeGain;');
const fragment=patch(lightGL,'float key=dot(n,l);',`
 if(surfaceMode==1){metal=1.;}
 if(surfaceMode==2){metal=0.;albedo=chalk;gloss=.47;}
 if(surfaceMode==3){metal=0.;albedo=verm;gloss=.9;}
 if(wires){
   color=vec4((b>=8. && b<48.)?vec3(.94,.95,1.):ink,1.);
   norm=vec4(n,vpos.z);return;
 }
 float key=dot(n,l);`);
const quad = head + 'void main(){gl_Position=vec4(gl_VertexID==1?3.:-1.,gl_VertexID==2?3.:-1.,0.,1.);}';
const options=kind=>'#define kind '+kind+'\n'+common;
export const vertexSource = kind=>options(kind)+vertex;
export const shapeNames=['Sphere','Wave','Ribbon','Frame'];
export function draws(b, capture=false, wire=false){
  // kind, u, v subdivisions, instance count, column count, row offset
  let jobs=[];
  function job(k,x,y,n=1,cols=1,oy=0){jobs.push([k,x,y,n,cols,oy]);}
  if(b>1.921 && b<8) job(1,wire?84:168,wire?130:384);
  if(b<8||b>=51.85) job(0,wire?32:96,wire?18:54);
  if(b>=8&&b<16){
    const [cnt,sub]=b<8.8?[9,56]:b<9.54?[23,36]:b<10.46?[41,22]:[65,16];
    const k=wire?10:capture?Math.min(24,sub):sub;
    const rows=b<14.36?cnt:51;
    job(0,k,k/2+2,cnt*rows,cnt,Math.floor(rows/2));
  }
  if(b>=16&&b<22.68)job(0,wire?12:32,wire?8:18,65);
  if(b>=19.7&&b<30.78) job(2,wire?162:512,wire?20:72);
  if(b>=30.78&&b<56.21) job(3,wire?40:80,wire?8:24,82);
  return jobs;
}
export function lattice(nx,ny){
  const uv=new Float32Array((nx+1)*(ny+1)*2);
  const idx=new Uint32Array(nx*ny*6);
  let p=0,i=0;
  for(let y=0;y<=ny;y++)for(let x=0;x<=nx;x++){
    uv[p++]=x/nx;uv[p++]=y/ny;
    if(x===nx||y===ny)continue;
    const a=y*(nx+1)+x;
    idx[i++]=a;idx[i++]=a+1;idx[i++]=a+nx+2;
    idx[i++]=a;idx[i++]=a+nx+2;idx[i++]=a+nx+1;
  }
  return {uv,idx};
}
function object(geom, mat){
  const item=new T.Mesh(geom,mat);
  item.frustumCulled=false;
  item.matrixAutoUpdate=false;
  return item;
}
function target(mrt=false){
  const rt=new T.WebGLRenderTarget(16,9,{
    type:mrt?T.HalfFloatType:T.UnsignedByteType, count:mrt?2:1,
    minFilter:mrt?T.NearestFilter:T.LinearMipmapLinearFilter,
    magFilter:mrt?T.NearestFilter:T.LinearFilter,generateMipmaps:!mrt,
    depthBuffer:mrt,stencilBuffer:false,
  });
  return rt;
}
export function createScene(canvas){
  const renderer=new T.WebGLRenderer({canvas,alpha:false,antialias:false,powerPreference:'high-performance',preserveDrawingBuffer:true});
  renderer.autoClear=false;
  const gl=renderer.getContext();
  let shaderError='';
  renderer.debug.onShaderError=(gl,p,vs,fs)=>{
    shaderError=[gl.getProgramInfoLog(p),gl.getShaderInfoLog(vs),gl.getShaderInfoLog(fs)].filter(Boolean).join(' / ');
    console.error(shaderError);
  };
  const ao=!!gl.getExtension('EXT_color_buffer_float');
  const g=target(true), comp=target(false);
  const cam=new T.Camera();
  const U={
    resolution:{value:new T.Vector2()},jitter:{value:new T.Vector2()},b:{value:0},
    countX:{value:1},offsetY:{value:0},weight:{value:1},
    diffuseMap:{value:g.textures[0]},aux:{value:g.textures[1]},composite:{value:comp.texture},
    orbit:{value:new T.Vector2()},zoom:{value:1},sizeGain:{value:1},deformation:{value:0},surfaceMode:{value:0},wires:{value:false},
  };
  const material=(vs,fs,depth=false)=>new T.RawShaderMaterial({
    vertexShader:vs,fragmentShader:fs,glslVersion:T.GLSL3,uniforms:U,
    side:T.DoubleSide,depthWrite:depth,depthTest:depth,depthFunc:T.LessDepth,blending:T.NoBlending
  });
  const tri=new T.BufferGeometry();
  tri.setAttribute('position',new T.BufferAttribute(new Float32Array(9),3));
  const pass=fs=>object(tri,material(quad,common+fs));
  const bg=pass(bgGL), post=pass(postGL), last=pass(finishGL.replace('f.y=1.-f.y;',''));
  const mats=[0,1,2,3].map(k=>material(vertexSource(k),options(k)+fragment,true));
  const objects=new Map();
  function shape(k,x,y){
    const key=[k,x,y].join('/');
    if(!objects.has(key)){
      const geo=new T.InstancedBufferGeometry();
      const {uv,idx}=lattice(x,y);
      geo.setAttribute('uv',new T.BufferAttribute(uv,2));
      geo.setIndex(new T.BufferAttribute(idx,1));
      objects.set(key,object(geo,mats[k]));
    }
    return objects.get(key);
  }
  let width=0;
  function draw(state){
    const {b,orbit,zoom,sizeGain,deformation,surfaceMode,wires}=state;
    const w=16*Math.max(20,Math.round(Math.min(1600,canvas.clientWidth*Math.min(1.7,window.devicePixelRatio||1))/16));
    if(w!==width){
      width=w;const h=w/16*9;
      renderer.setSize(w,h,false);U.resolution.value.set(w,h);
      g.setSize(w,h);comp.setSize(w,h);
    }
    U.b.value=b;U.orbit.value.set(...orbit);U.zoom.value=zoom;U.sizeGain.value=sizeGain;
    U.deformation.value=deformation;U.surfaceMode.value=surfaceMode;U.wires.value=wires;
    renderer.setRenderTarget(ao?g:null);
    renderer.clear(true,true,false);
    renderer.render(bg,cam);
    for(const [k,x,y,count,c,oy] of draws(b,false,wires)){
      const item=shape(k,x,y);
      item.geometry.instanceCount=count;
      item.material.wireframe=wires;
      U.countX.value=c;U.offsetY.value=oy;
      renderer.render(item,cam);
    }
    if(ao){
      renderer.setRenderTarget(comp);
      renderer.render(post,cam);
      renderer.setRenderTarget(null);
      renderer.render(last,cam);
    }
    if(shaderError)throw Error(shaderError);
  }
  return {draw,gl,renderer};
}



