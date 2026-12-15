// Read actual results of the animated vertex shader instead of exporting the UV grid.
import * as T from 'three';
import {GLTFExporter} from 'three/examples/jsm/exporters/GLTFExporter.js';
import {lattice,vertexSource,shapeNames,draws} from './scene.js';

function feedback(gl,state,job,uv){
  const [k,,,instances,cols,row]=job;
  const program=gl.createProgram(), shaders=[];
  const array=gl.createVertexArray(), input=gl.createBuffer(), output=gl.createBuffer();
  const tf=gl.createTransformFeedback();
  const vertexCount=uv.length/2;
  const floats=new Float32Array(vertexCount*instances*15);
  const compile=(type,source)=>{
    const s=gl.createShader(type);shaders.push(s);
    gl.shaderSource(s,'#version 300 es\n'+source);
    gl.compileShader(s);
    if(!gl.getShaderParameter(s,gl.COMPILE_STATUS))throw Error(gl.getShaderInfoLog(s));
    gl.attachShader(program,s);
  };
  try{
    compile(gl.VERTEX_SHADER,vertexSource(k));
    compile(gl.FRAGMENT_SHADER,'precision highp float;out vec4 color;void main(){color=vec4(0.);}');
    gl.transformFeedbackVaryings(program,['vpos','vn','base','params','tex'],gl.INTERLEAVED_ATTRIBS);
    gl.linkProgram(program);
    if(!gl.getProgramParameter(program,gl.LINK_STATUS))throw Error(gl.getProgramInfoLog(program));
    gl.useProgram(program);
    const at=n=>gl.getUniformLocation(program,n);
    gl.uniform2f(at('resolution'),1280,720);gl.uniform2f(at('orbit'),0,0);
    gl.uniform1i(at('countX'),cols);gl.uniform1i(at('offsetY'),row);
    for(const n of ['b','sizeGain','deformation','zoom'])gl.uniform1f(at(n),state[n]);
    gl.bindVertexArray(array);
    gl.bindBuffer(gl.ARRAY_BUFFER,input);gl.bufferData(gl.ARRAY_BUFFER,uv,gl.STATIC_DRAW);
    gl.enableVertexAttribArray(0);gl.vertexAttribPointer(0,2,gl.FLOAT,false,0,0);
    gl.bindTransformFeedback(gl.TRANSFORM_FEEDBACK,tf);
    gl.bindBuffer(gl.TRANSFORM_FEEDBACK_BUFFER,output);
    gl.bufferData(gl.TRANSFORM_FEEDBACK_BUFFER,floats.byteLength,gl.STREAM_READ);
    gl.bindBufferBase(gl.TRANSFORM_FEEDBACK_BUFFER,0,output);
    gl.enable(gl.RASTERIZER_DISCARD);
    gl.beginTransformFeedback(gl.POINTS);
    gl.drawArraysInstanced(gl.POINTS,0,vertexCount,instances);
    gl.endTransformFeedback();
    gl.getBufferSubData(gl.TRANSFORM_FEEDBACK_BUFFER,0,floats);
    return floats;
  }finally{
    gl.disable(gl.RASTERIZER_DISCARD);
    gl.bindBufferBase(gl.TRANSFORM_FEEDBACK_BUFFER,0,null);
    gl.bindBuffer(gl.TRANSFORM_FEEDBACK_BUFFER,null);gl.bindTransformFeedback(gl.TRANSFORM_FEEDBACK,null);
    gl.bindVertexArray(null);gl.bindBuffer(gl.ARRAY_BUFFER,null);gl.useProgram(null);
    gl.deleteTransformFeedback(tf);gl.deleteVertexArray(array);
    gl.deleteBuffer(input);gl.deleteBuffer(output);
    shaders.forEach(s=>gl.deleteShader(s));gl.deleteProgram(program);
  }
}
const white=[.97,.96,.92], black=[.054,.053,.06], red=[1,.21,.062];
const fract=x=>x-Math.floor(x);
function tint(k,v,i,b,mode){
  if(mode==1)return [.81,.84,.9];
  if(mode==2)return white;
  if(mode==3)return red;
  if(v[i+9]>.5 && !(k==2&&b>=25.46))return [.83,.86,.94];
  if(k==1){
    const d=v[i+13],f=fract(d*2.779-(b-2)*.612);
    return (d<.2||Math.abs(f-.089)<.024||Math.abs(f-.55)<.22+.12*Math.sin(d*3-b*1.53))?black:white;
  }
  if(k==2&&b>25.45&&b<30.05){
    const x=Math.cos(v[i+14]*Math.PI*2);
    const a=Math.max(0,Math.min(1,(b-25.24)/2.4));
    const u=Math.sign(x)*Math.abs(x)**(1-.82*a*a*(3-2*a));
    if(Math.abs(u)>.84||Math.abs(fract(v[i+13]*3+.372*b)-.5)<.026)return red;
    return Math.sin(u*5*Math.PI+1.1*b)>0?black:white;
  }
  return [v[i+6],v[i+7],v[i+8]];
}
function orient(g){
  const p=g.attributes.position.array,n=g.attributes.normal.array,ids=g.index.array;
  let sign=0;
  for(let i=0;i<ids.length;i+=3){
    const a=3*ids[i],b=3*ids[i+1],c=3*ids[i+2];
    const u=p[b]-p[a],v=p[b+1]-p[a+1],w=p[b+2]-p[a+2];
    const x=p[c]-p[a],y=p[c+1]-p[a+1],z=p[c+2]-p[a+2];
    sign+=(v*z-w*y)*n[a]+(w*x-u*z)*n[a+1]+(u*y-v*x)*n[a+2];
  }
  if(sign<0)for(let i=0;i<ids.length;i+=3){let t=ids[i];ids[i]=ids[i+1];ids[i+1]=t;}
}
function addMeshes(group,job,v,idx,count,state,mats){
  const [k,,,N,cols]=job;
  // A dense field is grouped by row to keep scene trees usable in DCC applications.
  const batch=N>200?cols:1;
  for(let part=0;part<N;part+=batch){
    if(v[part*count*15+2]<-100 && batch==1)continue;
    const n=count*batch;
    const pos=new Float32Array(n*3),nor=new Float32Array(n*3),rgb=new Uint8Array(n*3);
    const id=new Uint32Array(batch*idx.length);
    for(let j=0;j<batch;j++){
      for(let t=0;t<idx.length;t++)id[j*idx.length+t]=j*count+idx[t];
    }
    let chrome=0;
    for(let j=0;j<n;j++){
      const i=(part*count+j)*15;
      const l=Math.hypot(v[i+3],v[i+4],v[i+5]);
      chrome+=v[i+9];
      const c=tint(k,v,i,state.b,state.surfaceMode);
      for(let a=0;a<3;a++){
        pos[j*3+a]=v[i+a];
        nor[j*3+a]=l>1e-7?v[i+3+a]/l:Number(a==2);
        rgb[j*3+a]=Math.round(255*Math.min(1,Math.max(0,c[a]))**2.2);
      }
    }
    const geo=new T.BufferGeometry();
    geo.setAttribute('position',new T.BufferAttribute(pos,3));
    geo.setAttribute('normal',new T.BufferAttribute(nor,3));
    geo.setAttribute('color',new T.BufferAttribute(rgb,3,true));
    geo.setIndex(new T.BufferAttribute(id,1));
    geo.computeBoundingBox();
    if(geo.boundingBox.getSize(new T.Vector3()).lengthSq()<1e-10)continue;
    orient(geo);
    const metal=state.surfaceMode===1||(!state.surfaceMode && chrome/n>.5 && !(k===2&&state.b>=25.46));
    const obj=new T.Mesh(geo,mats[Number(metal)]);
    obj.name=shapeNames[k]+'_'+String(part/batch+1).padStart(3,'0');
    geo.boundingBox.getCenter(obj.position);
    geo.translate(-obj.position.x,-obj.position.y,-obj.position.z);
    group.add(obj);
  }
}
export async function snapshot(scene,state){
  const group=new T.Group();
  group.name='ECHO';
  group.userData={seconds:state.b*30/64,beat:state.b};
  const mats=[0,1].map(i=>new T.MeshStandardMaterial({
    name:i?'Chrome':'Lacquer',vertexColors:true,roughness:i?.169:.377,metalness:i?.928:0,side:T.DoubleSide
  }));
  scene.renderer.resetState();
  try{
    for(const job of draws(state.b,true)){
      const {uv,idx}=lattice(job[1],job[2]);
      const v=feedback(scene.gl,state,job,uv);
      addMeshes(group,job,v,idx,uv.length/2,state,mats);
    }
    if(!group.children.length)throw Error('这一帧没有可导出的几何体');
    return await new GLTFExporter().parseAsync(group,{binary:true,onlyVisible:true});
  }finally{
    scene.renderer.resetState();
    group.children.forEach(m=>m.geometry.dispose());mats.forEach(m=>m.dispose());
  }
}
