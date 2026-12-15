import * as T from 'three';
import {GLTFLoader} from 'three/examples/jsm/loaders/GLTFLoader.js';
import {GLTFExporter} from 'three/examples/jsm/exporters/GLTFExporter.js';
import {cfg,model} from './assets.generated.js';
const id=cfg.id;
const pi=Math.PI, {sin,cos}=Math;
const s=(a,b,t)=>{let u=Math.min(1,Math.max(0,(t-a)/(b-a)));return u*u*(3-2*u)};
function environment(){
 const w=512,h=256,a=new Float32Array(4*w*h);
 for(let j=0,k=0;j<h;j++)for(let i=0;i<w;i++,k+=4){
   const y=2*j/h-1,x=i/w;
   let v=.16+.25*(y+1);
   if(y<-.05&&y>-.24)v=.038;
   if(y>.68&&y<.82)v=3.5;
   if(x>.58&&x<.80&&y>.15&&y<.46)v=4.15;
   if(x>.18&&x<.205&&y>-.5&&y<.55)v=6;
   if(x>.38&&x<.57&&y>-.35&&y<.42)v=.052;
   if(x>.86&&x<.912&&y>-.47&&y<.60)v=4.;
   a[k]=v*.95;a[k+1]=v*.96;a[k+2]=v;a[k+3]=1;
 }
 const map=new T.DataTexture(a,w,h,T.RGBAFormat,T.FloatType);
 map.mapping=T.EquirectangularReflectionMapping;map.needsUpdate=true;return map;
}
function canvasMap(w,h){
 const c=document.createElement('canvas');c.width=w;c.height=h;
 const m=new T.CanvasTexture(c);m.colorSpace=T.SRGBColorSpace;m.anisotropy=4;return [c.getContext('2d'),m];
}
function record(){
 const [c,tex]=canvasMap(1024,1024);c.translate(512,512);
 let gr=c.createConicGradient(.3,0,0);
 ['#f46131','#ff9849','#e83c20','#282816','#101129','#313bb9','#7374ff','#edeaff','#3629a9','#252142','#f46131'].forEach((x,i)=>gr.addColorStop(i/10,x));
 c.fillStyle=gr;c.fillRect(-512,-512,1024,1024);
 for(let i=0;i<200;i++){
  c.globalAlpha=.22+.13*sin(i*37.8);c.lineWidth=.9;c.strokeStyle=i%2?'#180944':'#fff9f4';
  c.beginPath();c.arc(0,0,121+1.86*i,0,pi*2);c.stroke();
 }
 c.globalAlpha=1;c.beginPath();c.arc(0,0,132,0,2*pi);c.fillStyle='#151522';c.fill();
 c.rotate(.24);c.lineCap='round';c.lineWidth=15;c.strokeStyle='white';
 [14,30,49,30,14].forEach((x,i)=>{c.beginPath();c.moveTo((i-2)*23,-x);c.lineTo((i-2)*23,x);c.stroke()});
 return tex;
}
function glassPlane(w,h,tex,x,y,z){
 let m=new T.Mesh(new T.PlaneGeometry(w,h),new T.MeshBasicMaterial({map:tex,toneMapped:false,transparent:true}));
 m.position.set(x,y,z);return m;
}
function extra(root){
 if(id==='Melo'){
  const m=new T.Mesh(new T.CircleGeometry(.811,140),new T.MeshBasicMaterial({map:record(),toneMapped:false}));
  m.position.set(0,.222,.2705);m.name='Vinyl';root.add(m);
  return t=>m.rotation.z=-t*1.42;
 }
 if(id==='TIKO'){
  const [c,tex]=canvasMap(768,306);const m=glassPlane(3.29,1.306,tex,-1.29,1.233,.512);m.name='BeatDisplay';root.add(m);
  return t=>{
   c.fillStyle='#141711';c.fillRect(0,0,768,306);c.fillStyle='#ddff3f';
   for(let i=0;i<59;i++){
    const h=11+37*(1+.8*sin(3*t+i*.5))*(1+.7*cos(15*t-i*.8));
    let x=36+i*12;
    if(x<298||x>488)c.fillRect(x,146-h/2,6,h);
   }
   c.strokeStyle=c.fillStyle;c.lineWidth=12;c.beginPath();c.arc(390,129,70,.3,pi-.3);c.stroke();
   c.fillRect(354,92,12,42);c.fillRect(405,92,12,42);
   for(let i=0;i<16;i++){c.fillStyle=i===Math.floor(t*8)%16?'#ff4e10':'#becb45';c.fillRect(38+44*i,266,28,7)}
   tex.needsUpdate=true;
  };
 }
 if(id==='SHANLAN'){
  const [c,map]=canvasMap(512,200);
  c.lineWidth=4;c.lineJoin='round';c.strokeStyle='#614d34';c.fillStyle='#624f37';
  c.beginPath();c.moveTo(76,120);c.quadraticCurveTo(110,117,155,44);c.bezierCurveTo(197,-18,266,140,334,116);c.stroke();
  c.beginPath();c.moveTo(146,118);c.bezierCurveTo(258,112,226,-59,337,90);c.lineTo(433,121);c.stroke();
  c.textAlign='center';c.font='33px Georgia';c.fillText('S H A N L A N',250,174);
  const verts=[],uv=[],idx=[];
  for(let j=0;j<=12;j++)for(let i=0;i<=44;i++){
   const y=.41+j*.014,a=(i/44-.5)*.438;
   const r=1.0005-1.18*(y-.65)**2;
   verts.push(Math.sin(a)*r,y,Math.cos(a)*r);uv.push(i/44,j/12);
   const n=j*45+i;if(i*j)idx.push(n-46,n-45,n,n-46,n,n-1);
  }
  // Project the maker's mark onto the actual radial profile.
  let base=root.getObjectByName('porcelain');
  if(base){
   const points=base.geometry.attributes.position,profile=new Map();
   for(let i=0;i<points.count;i++)profile.set(points.getY(i),Math.hypot(points.getX(i),points.getZ(i)));
   const samples=[...profile].sort((a,b)=>a[0]-b[0]);
   for(let k=0;k<verts.length;k+=3){
    const y=verts[k+1],j=samples.findIndex(p=>p[0]>=y);if(j<=0)continue;
    const p=samples[j-1],q=samples[j];let r=p[1]+(q[1]-p[1])*(y-p[0])/(q[0]-p[0])+.003;
    const a=Math.atan2(verts[k],verts[k+2]);verts[k]=r*sin(a);verts[k+2]=r*cos(a);
   }
  }
  const geom=new T.BufferGeometry();geom.setIndex(idx);geom.setAttribute('position',new T.Float32BufferAttribute(verts,3));geom.setAttribute('uv',new T.Float32BufferAttribute(uv,2));
  const stamp=new T.Mesh(geom,new T.MeshBasicMaterial({map,transparent:true,depthWrite:false}));stamp.name='Seal';root.add(stamp);
  return ()=>{};
 }
 return ()=>{};
}
const staging={
 'ZAP-01':[.12,-.10,-.09,6.84,'#ffb428'],
 'MOKA-MINI':[.16,-.23,0,2.82,'#ffd49c'],
 'SHANLAN':[.33,-.22,0,16.5,'#bcb7a2'],
 'PRISM-01':[.23,-.48,-.17,7.7,'#252934'],
 'Melo':[.19,-.44,-.105,6.8,'#c3ccdf'],
 'NIGHTWAVE':[.139,-.28,.037,30,'#554481'],
 'TIKO':[.26,-.18,.095,4.1,'#e7b41c']
};
export async function createScene(canvas){
 const renderer=new T.WebGLRenderer({canvas,antialias:true,alpha:true,preserveDrawingBuffer:true,powerPreference:'high-performance'});
 renderer.toneMapping=T.ACESFilmicToneMapping;renderer.toneMappingExposure=1.06;
 const scene=new T.Scene(),camera=new T.PerspectiveCamera(31,16/9,.04,50);
 camera.position.z=6;
 const [pitch,yaw,roll,hero,bg]=staging[id];
 canvas.parentNode.style.background='radial-gradient(ellipse at 42% 32%, color-mix(in srgb, '+bg+' 77%, white),'+bg+' 68%,color-mix(in srgb, '+bg+' 83%, black))';
 scene.environment=environment();scene.environmentIntensity=.74;
 const light=(pos,c,p)=>{let l=new T.DirectionalLight(c,p);l.position.set(...pos);scene.add(l);};
 light([-3.5,4,3.8],0xfff1de,1.61);light([4,1,2],0xd3e5ff,.61);light([2.7,3,-4],0xfff6ed,2.04);
 const zip=Uint8Array.from(atob(model),s=>s.charCodeAt(0));
 const buffer=await new Response(new Blob([zip]).stream().pipeThrough(new DecompressionStream('gzip'))).arrayBuffer();
 const root=(await new GLTFLoader().parseAsync(buffer,'')).scene;
 const group=new T.Group(),pivot=new T.Group();group.add(pivot);pivot.add(root);scene.add(group);
 const updateExtra=extra(root);
 const box=new T.Box3().setFromObject(root);
 const center=box.getCenter(new T.Vector3()),dim=box.getSize(new T.Vector3());
 const size=Math.max(dim.y,dim.x/1.46);
 const scale=(id==='SHANLAN'?2.05:id==='TIKO'?2.19:2.31)/size;
 pivot.position.copy(center).negate();
 const nodes=[];
 root.traverse(m=>{
  if(!m.isMesh)return;
  const original=m.material;
  const mats=[original,
    new T.MeshStandardMaterial({color:0xc3c8d2,metalness:.93,roughness:.21,side:T.DoubleSide}),
    new T.MeshStandardMaterial({color:0xfff8e5,roughness:.51,side:T.DoubleSide}),
    new T.MeshStandardMaterial({color:0xfb4014,roughness:.34,metalness:.22,side:T.DoubleSide})];
  const groupName=m.name.split('_')[0];
  nodes.push({m,orig:m.position.clone(),mats,name:m.name,g:groupName});
 });
 const lines=new T.MeshBasicMaterial({color:['PRISM-01','NIGHTWAVE'].includes(id)?0xd9e9f7:0x211f22,wireframe:true,transparent:true,opacity:.31});
 let mist=null;
 if(id==='SHANLAN'){
   const a=new T.BufferGeometry(),v=new T.BufferAttribute(new Float32Array(600*3),3);a.setAttribute('position',v);
   mist=new T.Points(a,new T.PointsMaterial({size:.054,color:0xfffdfa,transparent:true,opacity:.045,depthWrite:false}));
   mist.frustumCulled=false;pivot.add(mist);
 }
 const [c,tex]=canvasMap(400,200);
 c.scale(2,1);let gr=c.createRadialGradient(100,100,0,100,100,100);gr.addColorStop(0,'#211a1594');gr.addColorStop(1,'#281f1b00');c.fillStyle=gr;c.fillRect(0,0,200,200);
 const shadow=glassPlane(4.2,.52,tex,0,-1.267,-.7);shadow.material.opacity=.46;scene.add(shadow);
 let width=0;
 const draw=state=>{
  const w=Math.max(320,Math.min(1600,Math.round(canvas.clientWidth*Math.min(devicePixelRatio||1,1.65))));
  if(width!==w){width=w;renderer.setSize(w,Math.round(w*9/16),false);}
  const t=state.t,de=state.deformation,pose=state.sizeGain;
  const fly=cfg.id==='PRISM-01'?(s(5.76,7.2,t)-s(8.6,9.72,t)):0;
  const spread=Math.min(1.28,Math.max(0,fly+de*.87));
  const dial=t*1.28+de*3.8;
  const a=sin((t-hero)*.74);
  const spin=id==='ZAP-01'?s(2,6.9,t)*Math.PI*2:0;
  group.rotation.set(pitch+.076*a+state.orbit[1],yaw+(.27+spread*.57)*sin((t-hero)*.78)+state.orbit[0]+spin-.59*spread,roll+.053*sin((t-hero)*1.4),'YXZ');
  group.scale.setScalar(scale*(1.+.092*spread)*state.zoom);
  group.position.y=.025*cos(t*2)-(id==='SHANLAN'?.19:0);
  pivot.scale.set(pose,1,pose);
  pivot.position.copy(center).multiply(pivot.scale).negate();
  shadow.scale.set(state.zoom*pose,state.zoom*.84,1);shadow.position.y=-1.31*state.zoom;
  shadow.visible=!state.wires;
  if(mist){
   const buf=mist.geometry.attributes.position;
   for(let j=0;j<buf.count;j++){
    const u=(t*.69+j/600)%1;
    buf.setXYZ(j,(.024+.11*u)*sin(12*u+j*541)+.11*u*cos(6*u+t),1.65+u*(.53+.29*de),(.025+.06*u)*cos(j*7.1-u*5.1));
   }
   buf.needsUpdate=true;mist.material.opacity=.004+.095*s(13,14,t)+.005*de;
  }
  updateExtra(t);
  const hits=Array(8).fill(0);
  if(cfg.hits)for(const [time,p,gain] of cfg.hits){let dt=t-time;if(dt>=0&&dt<.25)hits[p]=Math.max(hits[p],Math.exp(-dt*18)*gain);}
  for(const n of nodes){
    const {m,g,name,mats}=n;
    let base=mats[0];m.material=state.wires?lines:(base.isMeshBasicMaterial||(base.map&&name!=='label')||base.opacity<1||name.includes('print'))?base:mats[state.surfaceMode];
    m.position.copy(n.orig);
    if(id==='ZAP-01'){
      const u=Math.min(1,Math.max(0,s(11.95,12.47,t)-s(24.5,26.1,t)+de));group.rotation.x+=u*.53;
      if(g==='pull'||g==='open'){
        const r=(g==='pull'?-1.04:1.31)*u;const y=1.456,z=g==='pull'?.012:.05;
        m.rotation.x=r;m.position.set(0,y-y*cos(r)+z*sin(r),z-y*sin(r)-z*cos(r));
      }
      base.roughness=g==='water'?.12:base.roughness;
    }else if(id==='MOKA-MINI'){
      if(g==='lid')m.position.y+=.57*(s(3,4.28,t)-s(5.25,6.1,t))+.57*Math.max(0,de);
      if(g==='cup'){
        let u=s(6,8.28,t)-s(15.47,16.96,t);
        m.position.set(2.17*u,.444*u+.52*sin(pi*u)+.35*de,-1.39*u);
      }
      if(g==='filter')m.position.z+=de*.38;
    }else if(id==='SHANLAN'){
      if(g==='lamp')base.emissiveIntensity=.16+s(9.6,12,t)*1.4+de*.6;
      if(g==='porcelain'||g==='well'||g==='Seal'){m.scale.y=1+de*.23;m.position.y=-.174*de*.23;}
      if(mist)mist.position.y=(1.65-.174)*.23*de;
    }else if(id==='PRISM-01'){
      m.position.z=spread*([0,-49,-31,-16,17,32,50,39,58,0][+g.slice(1)]||0)/25;
      if(g==='L6'){let u=.39*sin(1.7*t)+1.18*s(10.1,12.8,t);m.rotation.z=u;m.position.y=.46*(1-cos(u));m.position.x=.46*sin(u);}
      if(name.includes('dot'))base.emissiveIntensity=.35+1.1*(sin(9*t)*.5+.5);
    }else if(id==='Melo'){
      if(g==='Vinyl'||name==='melo_5')m.position.z+=de*.34;
      if(name==='melo_13'||name==='melo_14')m.position.z-=.042*(.5+.5*sin(5.4*t));
      if(g==='Vinyl')m.rotation.z+=de*4;
    }else if(id==='NIGHTWAVE'){
      if(g.startsWith('antenna')){
        const ang=de*.4+.085*sin(1.45*t);m.rotation.z=ang;m.position.x=-82+82*cos(ang)+66*sin(ang);m.position.y=66+82*sin(ang)-66*cos(ang);
      }
      if(g==='knobmark'){const x=73,y=-28;m.rotation.z=-dial;m.position.x=x-x*cos(dial)-y*sin(dial);m.position.y=y+x*sin(dial)-y*cos(dial);}
    }else if(id==='TIKO'){
      let j=+g.slice(1);
      if(j>=1&&j<=8){
        m.position.z=-.076*hits[j-1]+de*.28;
        if(name==='P'+j+'_13'){base.emissive.setRGB(.86,1,.04);base.emissiveIntensity=hits[j-1]*2.9;}
      }
      if(j===9){
        const ang=.8*sin(1.4*t)+2*de;
        m.rotation.z=ang;m.position.set(2.394-2.394*cos(ang)+1.224*sin(ang),1.224-2.394*sin(ang)-1.224*cos(ang),de*.48);
      }
    }
  }
  renderer.render(scene,camera);
 };
 async function snapshot(){
  // Keep the current model pose but remove the orbit camera, wireframe and studio.
  const copy=new T.Group();copy.name=id;copy.scale.copy(pivot.scale);
  nodes.forEach(({m,mats})=>{const o=m.clone();if(o.material===lines)o.material=mats[0];copy.add(o)});
  return await new GLTFExporter().parseAsync(copy,{binary:true,onlyVisible:true,maxTextureSize:2048});
 }
 return {draw,snapshot};
}
