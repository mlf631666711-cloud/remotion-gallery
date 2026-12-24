(() => {
'use strict';
const $=q=>document.querySelector(q), app=$('#app'), stage=$('#stage'), reader=$('#reader');
const {scene,clamp,sweep,slide,s,near,mod}=Paper;
const reduce=matchMedia('(prefers-reduced-motion:reduce)').matches;
const N=items.length;
const pad=n=>String(n).padStart(2,'0');
const now=()=>performance.now()/1000;
const playIcon='M7 4 20 12 7 20z',stopIcon='M8 5v14 M16 5v14';
const svg=d=>'<svg viewBox="0 0 24 24" aria-hidden="true"><path d="'+d+'"/></svg>';
const vol='M3 9h4l5-4v14l-5-4H3z';
const loud=vol+' M16 8q4 4 0 8M19 5q7 7 0 14';
const muted=vol+' M16 9l6 6M22 9l-6 6';
const full='M4 10V4h6m4 0h6v6M4 14v6h6m4 0h6v-6';
const close='M6 6l12 12M18 6 6 18';
$('#prev').innerHTML=svg('M15 5l-7 7 7 7');$('#next').innerHTML=svg('M9 5l7 7-7 7');
$('#sound').innerHTML=svg(muted);$('#fs').innerHTML=svg(full);
$('#read').innerHTML=svg('M4 3h16v18H4zM8 8h8m-8 4h8m-8 4h5')+'查看提示词';
$('#copy').innerHTML=svg('M9 9h12v12H9zM5 15H3V3h12v2')+'复制提示词';$('#dismiss').innerHTML=svg(close);
const tickList=items.map((v,i)=>{
 const b=document.createElement('button');
 b.title=v.title;b.setAttribute('aria-label',v.title);b.onclick=()=>jump(i);
 $('#ticks').appendChild(b);
 return b;
});
const music=new Audio(song);music.loop=false;music.volume=.79;music.preload='auto';
const signature=imageOf(signatureURL);
let audible=false,portrait=false,stamp=0,finished=false,chromeAlpha=1;
const chromeNodes=[$('header'),$('footer')],after=$('#after');
function setChrome(alpha){
 if(alpha!==chromeAlpha){
   app.style.setProperty('--chrome',String(alpha));
   for(const el of chromeNodes)el.inert=alpha<.2;
   chromeAlpha=alpha;
 }
 after.hidden=!finished;
}
function restart(){
 finished=false;held=null;transition=null;playing=false;auto=true;
 epoch=now();t=0;stage.focus();syncMusic();
}
$('#again').onclick=restart;
$('#browse').onclick=()=>{freeze();manual.cursor=0;manual.pull=0;manual.clip=0;stage.focus()};

let t=1.015, epoch=0, current=0, lastIdx=-1,lastOpen, state=null,buttonOpen=false;
let auto=!reduce,manual={cursor:0,pull:0,clip:0,shine:3,p:0,dragLag:0};
let transition=null, playing=false, held=null, reading=false, pausedOnHide=false;
let toast=0;
function show(msg){
 clearTimeout(toast);
 $('#note').innerText=msg; $('#note').hidden=false;
 toast=setTimeout(()=>$('#note').hidden=true,2100);
}
function mediaURL(url){
 if(!url.startsWith('data:'))return url;
 const a=url.indexOf(','),data=atob(url.slice(a+1));
 const bytes=new Uint8Array(data.length);
 for(let i=0;i<data.length;i++)bytes[i]=data.charCodeAt(i);
 return URL.createObjectURL(new Blob([bytes],{type:'video/mp4'}));
}
function imageOf(url){const m=new Image();m.src=url;return m}
for(let item of items){
 item.cover=imageOf(item.cover);item.pull=imageOf(item.pull);item.pullV=imageOf(item.pullV);
 const v=document.createElement('video');
 v.playsInline=true;v.muted=true;v.disableRemotePlayback=true;v.preload='metadata';
 v.setAttribute('playsinline','');v.setAttribute('muted','');
 v.src=mediaURL(item.clip);
 item.v=v;item.clip=null;
}
const address=i=>'https://mlf631666711-cloud.github.io/remotion-gallery/downloads/'+items[i].slug+'.zip';
function syncUI(){
 setChrome(state.hud);
 if(state.active!==lastIdx){
  current=state.active;lastIdx=current;
  $('#counter').textContent=pad(current+1)+' / '+pad(N);
  $('#zip').href=address(current);
  $('#copy').title='复制《'+items[current].title+'》人工提示词';
  tickList.forEach((b,i)=>i===current?b.setAttribute('aria-current','true'):b.removeAttribute('aria-current'));
  for(const [i,it] of items.entries())if(i!==current&&!it.v.paused)it.v.pause();
 }
 const open=transition?transition.open:state.ext>.36;
 if(open!==lastOpen){
  lastOpen=buttonOpen=open;
  $('#pull').innerHTML=svg(open?'M3 12h17m-10-7-7 7 7 7':'M4 12h16m-7-7 7 7-7 7')+(open?'收回卡片':'抽出提示词');
 }
}
function syncMusic(){
 $('#auto i').innerHTML=svg(auto?stopIcon:playIcon);
 $('#auto span').innerText=auto?'暂停展播':'自动展播';
 $('#auto').setAttribute('aria-pressed',String(auto));
 $('#sound').innerHTML=svg(audible?loud:muted);
 $('#sound').setAttribute('aria-label',audible?'关闭配乐':'开启配乐');
 $('#sound').setAttribute('aria-pressed',String(audible));
 if(!auto||finished||!audible||reading||document.hidden){music.pause();return}
 music.currentTime=Math.min(t,Paper.duration);
 music.play().catch(()=>{if(auto&&audible&&!reading){audible=false;syncMusic();show('未能开启配乐，请重新点击声音按钮')}});
}
function freeze(){
 if(!state)return;
 if(auto || transition || finished){
  const c=state.layers.find(e=>e.kind===1&&e.i===state.active);
  manual={cursor:finished?N-1:auto?Paper.position(t):manual.cursor,pull:state.ext,clip:state.clip,shine:c?.shine??3,dragLag:0,p:0};
 }
 finished=false;auto=false;transition=null;playing=false;syncMusic();
}
function roll(){
 if(finished){restart();return}
 if(auto){freeze();return}
 if(!state)return;
 transition=null;auto=true;playing=false;
 t=current*6+(state.ext>.45?Math.min(5.05,1.35+state.clip):.935);
 epoch=now()-t;syncMusic();
}
function animateTo(n,open){
 freeze();
 const a=manual.cursor,d=near(n-a);
 const mv=Math.abs(d)>.002;
 const closeFor=manual.pull>.001&&mv?.36:0;
 const moveFor=mv?Math.min(1.15,.63+.139*Math.abs(d)):0;
 const pullFor=open?.59:(!mv&&manual.pull>0?.41:0);
 transition={a,d,from:manual.pull,open,start:now(),closeFor,moveFor,pullFor,dur:closeFor+moveFor+pullFor,mv};
 if(!mv&&open)manual.clip=0;
}
function jump(n){animateTo(mod(n),false)}
function step(by){jump((transition?Math.round(transition.a+transition.d):current)+by)}
function pull(){animateTo(current,!buttonOpen)}
function manualTick(dt){
 if(transition){
  let {a,d,from,open,start,closeFor,moveFor,pullFor,dur,mv}=transition;
  const u=reduce?dur+1:now()-start;
  if(u<closeFor){manual.pull=from*(1-sweep(u/closeFor));}
  else if(u<closeFor+moveFor){
   const f=(u-closeFor)/moveFor;
   manual.cursor=a+d*slide(f,.023);
   manual.dragLag=-.061*Math.sign(d)*Math.sin(Math.PI*f)**2;
   manual.pull=0;manual.clip=0;manual.shine=(f-.53)*1.74;
  }else{
   manual.cursor=a+d;manual.dragLag=0;
   const f=pullFor?(u-closeFor-moveFor)/pullFor:1;
   manual.pull=open?(mv?0:from)+(1-(mv?0:from))*slide(f,.014):(mv?0:from)*(1-sweep(f));
   if(open)manual.clip+=dt;
  }
  if(u>=dur){
   manual.cursor=mod(Math.round(a+d));manual.pull=Number(open);
   transition=null;playing=open;
  }
 }else if(!held){
  if(playing)manual.clip=mod(manual.clip+dt,4.45);
  if(!reduce&&manual.shine<1.32)manual.shine+=dt*1.85;
 }
}
function clipTick(){
 const v=items[current].v;
 const play=state.ext>.001&&!reading&&(auto||playing||transition?.open);
 if(state.ext<=.001){if(!v.paused)v.pause();return}
 const target=mod(state.clip,4.46);
 if(v.readyState>=1&&!v.seeking&&Math.abs(v.currentTime-target)>(play?.119:.03))v.currentTime=target;
 if(play&&v.paused&&!v._pending){v._pending=true;v.play().catch(()=>{}).finally(()=>v._pending=false)}
 if(!play&&!v.paused)v.pause();
}
function resize(){
 const w=app.clientWidth,h=app.clientHeight;
 portrait=w<=h;
 const scale=Math.min(devicePixelRatio||1,Math.max(1,2240/Math.max(w,h)),2.5);
 stage.style.width=w+'px';stage.style.height=h+'px';
 stage.width=Math.round(scale*w);stage.height=Math.round(scale*h);
}
// Frame the cards inside the controls. The studio gradient fills the whole viewport.
function fit(sc){
 const w=stage.clientWidth,h=stage.clientHeight;
 const fit=Math.max(.01,Math.min(w/sc.width,(h-(portrait?120:0))/sc.height));
 const dx=(w/fit-sc.width)*.5,dy=(h/fit-sc.height)*.5-(portrait?23/fit:0);
 for(const l of sc.layers){
  l.x+=dx;l.y+=dy;
  if(l.kind===2)l.mask+=portrait?-dy:dx;
 }
 sc.width=w/fit;sc.height=h/fit;
 return sc;
}
function renderer(){
 const gl=stage.getContext('webgl2',{antialias:false,alpha:false,depth:false,stencil:false});
 if(!gl)return fallback();
 function shader(type,src){
  const h=gl.createShader(type);
  gl.shaderSource(h,'#version 300 es\nprecision highp float;\n#define SIGN_Y -1.\n'+src);
  gl.compileShader(h);
  if(!gl.getShaderParameter(h,gl.COMPILE_STATUS))throw new Error(gl.getShaderInfoLog(h));
  return h;
 }
 const prog=gl.createProgram();
 gl.attachShader(prog,shader(gl.VERTEX_SHADER,vert));
 gl.attachShader(prog,shader(gl.FRAGMENT_SHADER,frag));
 gl.linkProgram(prog);
 if(!gl.getProgramParameter(prog,gl.LINK_STATUS))throw new Error(gl.getProgramInfoLog(prog));
 gl.useProgram(prog);
 const U={};
 'angle pad bounds screen tex movie kind fx info'.split(' ').forEach(key=>U[key]=gl.getUniformLocation(prog,key));
 gl.uniform1i(U.tex,0);gl.uniform1i(U.movie,1);
 const buf=gl.createBuffer();gl.bindBuffer(gl.ARRAY_BUFFER,buf);
 gl.bufferData(gl.ARRAY_BUFFER,new Float32Array([-1,-1,1,-1,-1,1,1,1]),gl.STATIC_DRAW);
 const attr=gl.getAttribLocation(prog,'vertex');gl.enableVertexAttribArray(attr);gl.vertexAttribPointer(attr,2,gl.FLOAT,false,0,0);
 function make(img){
  const e=gl.createTexture();gl.bindTexture(gl.TEXTURE_2D,e);
  const p=(key,val)=>gl.texParameteri(gl.TEXTURE_2D,key,val);
  p(gl.TEXTURE_WRAP_S,gl.CLAMP_TO_EDGE);p(gl.TEXTURE_WRAP_T,gl.CLAMP_TO_EDGE);p(gl.TEXTURE_MAG_FILTER,gl.LINEAR);
  p(gl.TEXTURE_MIN_FILTER,img?gl.LINEAR_MIPMAP_LINEAR:gl.LINEAR);
  if(img){gl.texImage2D(gl.TEXTURE_2D,0,gl.RGBA,gl.RGBA,gl.UNSIGNED_BYTE,img);gl.generateMipmap(gl.TEXTURE_2D)}
  else gl.texImage2D(gl.TEXTURE_2D,0,gl.RGBA,1,1,0,gl.RGBA,gl.UNSIGNED_BYTE,new Uint8Array([26,30,38,255]));
  return e;
 }
 for(const it of items){it.a=make(it.cover);it.b=make(it.pull);it.vertical=make(it.pullV)}
 const signatureTexture=make(signature);
 gl.activeTexture(gl.TEXTURE1);
 const movie=make(null);gl.activeTexture(gl.TEXTURE0);
 gl.enable(gl.BLEND);gl.blendFunc(gl.SRC_ALPHA,gl.ONE_MINUS_SRC_ALPHA);
 let vi=-1,vt=-1;
 stage.addEventListener('webglcontextlost',e=>{e.preventDefault();show('渲染已暂停，正在恢复')});
 stage.addEventListener('webglcontextrestored',()=>location.reload());
 function sceneDraw(sc){
  const {width,height,layers}=sc;
  gl.viewport(0,0,stage.width,stage.height);
  gl.uniform2f(U.screen,width,height);
  gl.uniform4f(U.bounds,width/2,height/2,width,height);
  gl.uniform1i(U.kind,0);gl.uniform1f(U.angle,0);gl.uniform1f(U.pad,0);
  gl.drawArrays(gl.TRIANGLE_STRIP,0,4);
  for(const l of layers){
   const it=items[l.i];
   gl.uniform1i(U.kind,l.kind);gl.uniform1f(U.pad,82);
   gl.uniform4f(U.bounds,l.x,l.y,l.w,l.h);gl.uniform1f(U.angle,l.a);
   gl.uniform4f(U.fx,l.light,l.blur,l.opacity,l.shine);
   gl.uniform4f(U.info,l.tier??l.mask,l.glint??l.open,l.i,l.reveal??l.fold??0);
   gl.bindTexture(gl.TEXTURE_2D,l.kind===4?signatureTexture:l.kind===1?it.a:(portrait?it.vertical:it.b));
   if(l.kind===2){
    const v=it.v;
    if(vi!==l.i||v.currentTime!==vt){
     gl.activeTexture(gl.TEXTURE1);
     gl.bindTexture(gl.TEXTURE_2D,movie);
     if(v.readyState>=2){
       gl.texImage2D(gl.TEXTURE_2D,0,gl.RGBA,gl.RGBA,gl.UNSIGNED_BYTE,v);
       vi=l.i;vt=v.currentTime;
     }else if(vi!==l.i){
       gl.texImage2D(gl.TEXTURE_2D,0,gl.RGBA,1,1,0,gl.RGBA,gl.UNSIGNED_BYTE,new Uint8Array([25,29,38,255]));vi=l.i;vt=-1;
     }
     gl.activeTexture(gl.TEXTURE0);
    }
   }
   gl.drawArrays(gl.TRIANGLE_STRIP,0,4);
  }
 }
 return sceneDraw;
}
function fallback(){
 const c=stage.getContext('2d');
 return sc=>{
  c.setTransform(stage.width/sc.width,0,0,stage.height/sc.height,0,0);
  const bg=c.createLinearGradient(0,0,sc.width*.83,sc.height);
  bg.addColorStop(0,'#373431');bg.addColorStop(.19,'#48423b');bg.addColorStop(.60,'#101012');bg.addColorStop(.78,'#0b0b0d');bg.addColorStop(1,'#232931');
  c.fillStyle=bg;c.fillRect(0,0,sc.width,sc.height);
  for(const l of sc.layers){
   const it=items[l.i];c.save();
   if(l.kind===2){c.beginPath();c.rect(Math.max(0,l.mask),Math.max(0,-l.mask),sc.width,sc.height);c.clip()}
   c.translate(l.x,l.y);c.rotate(l.a);c.translate(-l.w/2,-l.h/2);
   c.globalAlpha=l.opacity*l.light;
   if(l.kind===4){
     c.beginPath();c.rect(0,0,l.w*l.reveal,l.h);c.clip();
     c.drawImage(signature,0,0,l.w,l.h);c.restore();continue
   }
   if(l.fold>.78){
     const w=l.w,h=l.h,corner=9*w/32*s(.78,1,l.fold);
     c.beginPath();c.moveTo(0,0);
     if(l.tier===1){c.lineTo(w-h/2,0);c.lineTo(w,h/2);c.lineTo(w-h/2,h)}
     else{c.lineTo(w-(l.tier===0?corner:0),0);c.lineTo(w-(l.tier===2?corner:0),h)}
     c.lineTo(0,h);c.closePath();c.fillStyle='#e7d5b8';c.fill();c.restore();continue
   }
   c.beginPath();c.roundRect(0,0,l.w,l.h,l.kind===1?l.w*.09:37);c.clip();
   if(l.blur>1)c.filter='blur('+l.blur*.43+'px)';
   c.drawImage(l.kind===1?it.cover:(portrait?it.pullV:it.pull),0,0,l.w,l.h);
   if(l.fold>0){c.globalAlpha*=s(.12,.70,l.fold);c.fillStyle="#faf6ee";c.fillRect(0,0,l.w,l.h)}
   if(l.kind===2&&it.v.readyState>=2){if(portrait){c.translate(55-128*1.064,27);c.scale(1.064,1.064)}c.beginPath();c.roundRect(128,242,688,387,22);c.clip();c.drawImage(it.v,128,242,688,387)}
   c.restore()
  }
 }
}


function point(e){
 const r=stage.getBoundingClientRect();
 return [(e.clientX-r.x)/r.width*state.width,(e.clientY-r.y)/r.height*state.height];
}
function hit(e){
 const [x,y]=point(e);
 return state.layers.slice().reverse().find(l=>{
  const u=x-l.x,v=y-l.y,c=Math.cos(l.a),q=Math.sin(l.a);
  return Math.abs(c*u+q*v)<l.w/2&&Math.abs(-q*u+c*v)<l.h/2&&x>=l.mask&&y>=-l.mask;
 });
}
stage.onpointerdown=e=>{
 if(!state||!e.isPrimary||e.button)return;
 if(state.ending){freeze();return}
 const [x,y]=point(e);
 freeze();manual.dragLag=0;
 stage.setPointerCapture(e.pointerId);
 held={x,y,el:hit(e),initial:state.ext,cursor:manual.cursor,moved:false,v:0,lastT:now(),lastX:x};
};
stage.onpointermove=e=>{
 if(!held||!e.isPrimary)return;
 const [x,y]=point(e), dx=x-held.x,dy=y-held.y;
 if(!held.moved&&Math.hypot(dx,dy)<14)return;
 if(!held.moved)held.vertical=portrait&&Math.abs(dy)>Math.abs(dx);
 held.moved=true;
 if(held.vertical)manual.pull=clamp(held.initial+dy/443);
 else{
  manual.pull=Math.max(0,held.initial-Math.abs(dx)/293);
  manual.cursor=held.cursor+dx/532;
  held.v=.6*held.v+.4*(x-held.lastX)/Math.max(.008,now()-held.lastT);
  held.lastX=x;held.lastT=now();
 }
};
function release(e){
 if(!held)return;
 const h=held;held=null;
 if(h.moved){
  if(h.vertical)animateTo(current,manual.pull>.5);
  else {
   const v=now()-h.lastT<.13?Math.min(.69,Math.max(-.69,h.v/3500)):0;
   jump(Math.round(manual.cursor+v));
  }
 }else if(h.el?.kind===2){readAll()}
 else if(h.el?.i!==undefined&&h.el.i!==current)jump(h.el.i);
 else pull();
}
stage.onpointerup=release;
stage.onpointercancel=()=>{held=null;jump(current)};
function readAll(){
 if(reader.open||!state)return;
 freeze();
 reading=true;items[current].v.pause();
 const item=items[current];
 $('#genre').textContent=pad(current+1)+'　'+item.style;
 $('#reader h2').textContent=item.title;
 selectVersion(false);
 reader.showModal();
}
$('#brief').onclick=()=>selectVersion(false);
$('#reference').onclick=()=>selectVersion(true);
function selectVersion(reference){
 const text=$('#text'),item=items[current];
 $('#brief').setAttribute('aria-pressed',String(!reference));
 $('#reference').setAttribute('aria-pressed',String(reference));
 const content=reference?item.reference:item.prompt;
 text.replaceChildren();
 // Preserve clipboard and saved text, including line breaks and the author's punctuation.
 for(const p of content.split(/((?:视觉风格|氛围|节奏)：)/g)){
   if(/^(视觉风格|氛围|节奏)：$/.test(p)){
     const label=document.createElement('strong');label.textContent=p;text.appendChild(label)
   }else text.appendChild(document.createTextNode(p))
 }
 $('#part').textContent='复制提示词';
 text.scrollTop=0;
}
async function copy(str,part=false){
 let ok=false;
 try{await navigator.clipboard.writeText(str);ok=true}catch{
  const t=document.createElement('textarea');
  (part?reader:app).appendChild(t);
  t.style.cssText='position:fixed;inset:0;opacity:0';t.value=str;t.select();
  try{ok=document.execCommand('copy')}catch{}
  t.remove()
 }
 if(ok){
  if(part){$('#part').textContent='已复制';setTimeout(()=>$('#part').textContent='复制提示词',1550)}
  else show('已复制《'+items[current].title+'》人工提示词')
 }else{
  if(!part){readAll();$('#text').textContent=str}
  const sel=getSelection(),rng=document.createRange();rng.selectNodeContents($('#text'));sel.removeAllRanges();sel.addRange(rng);
  $('#part').textContent='请手动复制'
 }
}
$('#read').onclick=readAll;
$('#dismiss').onclick=()=>reader.close();
reader.onclick=e=>{if(e.target===reader){const r=reader.getBoundingClientRect();if(e.clientX<r.x||e.clientX>r.right||e.clientY<r.y||e.clientY>r.bottom)reader.close()}};
reader.onclose=()=>{reading=false;stamp=now();playing=manual.pull>.6};
$('#part').onclick=()=>copy($('#text').textContent,true);
$('#copy').onclick=()=>copy(items[current].prompt);
$('#md').onclick=()=>{
 const link=document.createElement('a'),url=URL.createObjectURL(new Blob([$('#text').textContent],{type:'text/markdown;charset=utf-8'}));
 link.download=items[current].slug+($('#reference').getAttribute('aria-pressed')==='true'?'-STYLE.md':'-PROMPTS.md');link.href=url;link.click();
 setTimeout(()=>URL.revokeObjectURL(url),30000)
};
$('#auto').onclick=roll;$('#prev').onclick=()=>step(-1);$('#next').onclick=()=>step(1);$('#pull').onclick=pull;
$('#sound').onclick=()=>{audible=!audible;if(audible&&!auto)roll();else syncMusic()};
$('#fs').onclick=async()=>{try{if(document.fullscreenElement)await document.exitFullscreen();else await app.requestFullscreen()}catch{show('此浏览器不支持全屏')}};
if(!document.fullscreenEnabled)$('#fs').hidden=true;
addEventListener('keydown',e=>{
 if(!state||reader.open||e.metaKey||e.ctrlKey||e.altKey)return;
 if(e.code==='ArrowRight'||e.code==='ArrowLeft'){e.preventDefault();step(e.code==='ArrowRight'?1:-1)}
 else if(e.code==='Space'&&!e.repeat&&!e.target.closest('button,a')){e.preventDefault();roll()}
 else if(e.code==='Enter'&&!e.target.closest('button,a')){e.preventDefault();pull()}
 else if(e.code==='Escape'&&buttonOpen)animateTo(current,false);
 else if(e.code==='KeyM')$('#sound').click();
 else if(e.code==='KeyF')$('#fs').click();
 else if(e.key>='1'&&e.key<='8'&&e.key.length===1)jump(Number(e.key)-1)
});
addEventListener('resize',resize);
document.addEventListener('visibilitychange',()=>{
 if(document.hidden){music.pause();items[current].v.pause();pausedOnHide=true}
 else if(pausedOnHide){pausedOnHide=false;stamp=now();epoch=stamp-t;syncMusic()}
});
async function init(){
 resize();
 await Promise.all([signature.decode(),...items.flatMap(r=>[r.cover.decode(),r.pull.decode(),r.pullV.decode()])]);
 const render=renderer();
 stamp=now();epoch=stamp-t;
 syncMusic();
 function draw(){
  const time=now(),dt=clamp(time-stamp);
  stamp=time;
  if(!document.hidden&&!reading){
   if(auto){
     t=audible&&music.ended?Paper.duration:audible&&!music.paused&&music.readyState>=2?music.currentTime:time-epoch;
     if(t>=Paper.duration){
       t=Paper.duration;finished=true;auto=false;syncMusic();
     }
   }else if(!finished)manualTick(dt);
   state=fit(scene(t,auto||finished?null:manual,portrait));
   syncUI();clipTick();render(state);
  }
  requestAnimationFrame(draw)
 }
 draw();$('#load').hidden=true;
}
init().catch(e=>{console.error(e);$('#load').textContent='请在 Chrome 或 Edge 中打开完整文件。'});
})();
