import {createScene} from './scene.js';
import {snapshot} from './export.js';
import {data, prompts} from './assets.generated.js';
const $=s=>document.querySelector(s);
const icons={
 play:'<path d="M6 3.8a1 1 0 0 1 1.5-.9l13.1 8.2a1 1 0 0 1 0 1.8L7.5 21.1a1 1 0 0 1-1.5-.9Z" fill="currentColor" stroke="none"/>',
 pause:'<path d="M6 4h4v16H6zm8 0h4v16h-4z" fill="currentColor" stroke="none"/>',
 arrow:'<path d="M5 19 19 5M5 5h14v14"/>',
 loud:'<path d="M11 4 5.5 9H2v6h3.5l5.5 5zM15 8q4 4 0 8M18 4.75q7 7.25 0 14.5"/>',
 mute:'<path d="M11 4 5.5 9H2v6h3.5l5.5 5zM16 9l6 6m-6 0 6-6"/>',
 loop:'<path d="m16 2 4 4-4 4M4 12V9q0-3 3-3h13M8 22l-4-4 4-4m12-2v3q0 3-3 3H4"/>',
 expand:'<path d="M3 9V3h6M15 3h6v6M3 15v6h6m6 0h6v-6"/>',
 download:'<path d="M12 3v12m-5-5 5 5 5-5M3 15v5h18v-5"/>',
 cube:'<path d="m12 2 9 5v10l-9 5-9-5V7zM3 7l9 5 9-5m-9 5v10"/>',
 orbit:'<circle cx="12" cy="12" r="3"/><path d="M16 7c4 1 6.5 2.7 6.5 5S18 17.5 12 17.5 1.5 15 1.5 12 6 6.5 12 6.5L9 4m3 2.5-3 3"/>',
 reset:'<path d="M3 4v6h6M3 10a9 9 0 1 1 1.6 7"/>',
 close:'<path d="m5 5 14 14M5 19 19 5"/>',
 copy:'<rect x="8" y="8" width="12" height="13" rx="2"/><path d="M15 5V3H4v12h1"/>'
};
function icon(el,name){
  el.innerHTML='<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">'+icons[name]+'</svg>';
}
document.querySelectorAll('i[data-icon]').forEach(i=>icon(i,i.dataset.icon));
const pressed=(el,v)=>el.setAttribute('aria-pressed',String(v));
function fill(input){
  input.style.setProperty('--fill',100*(input.valueAsNumber-Number(input.min))/(Number(input.max)-Number(input.min))+'%');
}
const film=$('#video'),canvas=$('#view'),cover=$('#cover'),seek=$('#progress'),theater=$('#theater');
const lite=!data.film;
const media=lite?new Audio(data.sound):film;
if(lite)$('#filmTab').textContent='实时放映';
else film.src=data.film;
media.loop=true;
cover.style.backgroundImage='url('+data.cover+')';
const scenes=[
  ['片名',0,0],['涟漪',125,56],['球阵',352,225],['珠链',512,450],['金属结',654,590],
  ['织带',750,715],['隧道',1038,866],['折叠',1227,1144],['花轮',1390,1335],['回响',1642,1575]
];
const fmt=s=>'00:'+String(Math.floor(s)).padStart(2,'0');
const frames=scenes.map(([name,frame],i)=>{
  const btn=document.createElement('button');
  btn.innerHTML='<b></b><span><em>'+String(i+1).padStart(2,'0')+'</em>'+name+'</span>';
  btn.firstChild.style.backgroundImage='url('+data.reel+')';
  btn.firstChild.style.backgroundPosition=100*i/9+'% 0';
  btn.title=name+' · '+(frame/60).toFixed(2)+' 秒';
  btn.onclick=()=>{pause();jump(frame/60);};
  $('#reel').append(btn);
  return btn;
});
let lab=false,scene=null,turn=false,dirty=true,still=true,active=-1,modelError=false;
let prev=performance.now(),duration=30,time=0,hideNotice,drag=null,loop=true;
const state={b:0,zoom:1,sizeGain:1,deformation:0,orbit:[0,0],surfaceMode:0,wires:false};
function notify(text,permanent=false){
  const n=$('#notice');n.textContent=text;n.hidden=false;clearTimeout(hideNotice);
  if(!permanent)hideNotice=setTimeout(()=>n.hidden=true,3300);
}
function timer(sec){
  time=Math.max(0,Math.min(duration,sec));
  const frame=Math.round(time*60);
  seek.value=frame;fill(seek);
  $('#stamp').textContent=fmt(time);
  seek.setAttribute('aria-valuetext',time.toFixed(2)+' 秒');
  const i=scenes.findLastIndex(s=>s[2]<=frame);
  if(i!==active){
    active=i;frames.forEach((e,j)=>pressed(e,j===i));
    $('#meshNo').textContent='GEOMETRY / '+String(i+1).padStart(2,'0');
    $('#meshName').textContent=scenes[i][0];
  }
  state.b=(Math.min(time,30-1/60))*64/30;
  dirty=true;
}
function paint(){
  if((!lab&&!lite)||still||modelError)return;
  try{
    if(!scene)scene=createScene(canvas);
    scene.draw(lab?state:{...state,sizeGain:1,zoom:1,deformation:0,wires:false,orbit:[0,0],surfaceMode:0});
    dirty=false;
  }catch(e){
    modelError=true;pause();
    console.error(e);
    $('#saveModel').disabled=true;
    if(!lite){lab=false;layout();notify('3D 渲染不可用，已切回原片。请开启浏览器硬件加速。',true);}
    else {cover.hidden=false;notify('需要 WebGL 2，请在支持硬件加速的浏览器中打开。',true);}
  }
}
function layout(){
  document.body.classList.toggle('lab',lab);
  $('#editor').hidden=!lab;canvas.hidden=!(lab||lite);film.hidden=lab||lite;
  $('#engine').textContent=lab||lite?'THREE.JS  /  WEBGL 2':'30 SEC  ·  60 FPS  ·  STEREO';
  pressed($('#filmTab'),!lab);pressed($('#labTab'),lab);
  dirty=true;
}
function changeMode(value){
  if(value===lab)return;
  if(value&&modelError)return notify('当前浏览器无法创建 WebGL 2 场景。',true);
  pause();lab=value;layout();
  if(lab && still)jump(654/60);
  if(!lab)toggleTurn(false);
  paint();
}
$('#labTab').onclick=()=>changeMode(true);
$('#filmTab').onclick=()=>changeMode(false);
function jump(t){
  cover.hidden=true;still=false;
  t=Math.max(0,Math.min(30,t));
  media.currentTime=Math.min(30-1/600,t);
  timer(t);
}
function showPlay(){
  icon($('#play i'),media.paused?'play':'pause');
  $('#play').setAttribute('aria-label',media.paused?'播放':'暂停');
}
function pause(){media.pause();showPlay();}
async function togglePlay(){
  if(!media.paused){pause();return;}
  if(still||time>=29.995)jump(0);
  try{await media.play();showPlay();}catch(e){if(e.name!=='AbortError')notify('无法播放媒体，请使用 Chrome 或 Edge 打开。');}
}
media.onplay=showPlay;media.onpause=showPlay;
media.onended=()=>{timer(30);showPlay();};
cover.onclick=togglePlay;film.onclick=togglePlay;$('#play').onclick=togglePlay;
seek.oninput=()=>{pause();jump(seek.valueAsNumber/60);};
$('#volume').onclick=()=>{
  media.muted=!media.muted;icon($('#volume i'),media.muted?'mute':'loud');
  $('#volume').setAttribute('aria-label',media.muted?'取消静音':'静音');pressed($('#volume'),media.muted);
};
$('#loop').onclick=()=>{loop=!loop;media.loop=loop;pressed($('#loop'),loop);};
$('#fullscreen').onclick=async()=>{
  if(document.fullscreenElement){await document.exitFullscreen();return;}
  try{await theater.requestFullscreen();}catch{theater.classList.toggle('expanded');}
};
document.addEventListener('fullscreenchange',()=>dirty=true);
new ResizeObserver(()=>dirty=true).observe(canvas);
const sb=$('#sizeGain'),de=$('#deformation'),zm=$('#zoom');
function options(){
  state.sizeGain=sb.valueAsNumber/100;state.deformation=de.valueAsNumber/100;state.zoom=zm.valueAsNumber/100;
  $('#sizeOut').textContent=sb.value+'%';$('#defOut').textContent=de.value;$('#zoomOut').textContent=zm.value+'%';
  for(const el of [sb,de,zm])fill(el);
  dirty=true;
}
for(const el of [sb,de,zm])el.oninput=options;
const swatches=Array.from($('#swatches').children);
function swatch(i){state.surfaceMode=i;swatches.forEach((btn,k)=>pressed(btn,i===k));dirty=true;}
swatches.forEach((btn,i)=>btn.onclick=()=>swatch(i));
function toggleTurn(v){turn=v;pressed($('#turn'),turn);}
$('#turn').onclick=()=>toggleTurn(!turn);
$('#wire').onclick=()=>{state.wires=!state.wires;pressed($('#wire'),state.wires);dirty=true;};
function resetCamera(){state.orbit=[0,0];toggleTurn(false);zm.value=100;options();}
$('#reset').onclick=()=>{
  sb.value=100;de.value=0;swatch(0);if(state.wires)$('#wire').click();resetCamera();
};
canvas.ondblclick=()=>{if(lab)resetCamera();};
canvas.onpointerdown=e=>{
  if(!lab)return;
  drag=[e.clientX,e.clientY,...state.orbit];
  canvas.setPointerCapture(e.pointerId);toggleTurn(false);
};
canvas.onpointermove=e=>{
  if(!drag)return;
  const gain=4.8/canvas.clientWidth;
  state.orbit=[drag[2]+(e.clientX-drag[0])*gain,drag[3]+(e.clientY-drag[1])*gain];
  dirty=true;
};
canvas.onpointerup=canvas.onpointercancel=()=>{drag=null;};
canvas.onclick=()=>{if(!lab)togglePlay();};
canvas.onwheel=e=>{
  if(!lab)return;
  e.preventDefault();
  zm.value=zm.valueAsNumber-Math.sign(e.deltaY)*5;options();
};
function save(name,blob){
  const link=document.createElement('a');link.download=name;
  link.href=URL.createObjectURL(blob);link.click();setTimeout(()=>URL.revokeObjectURL(link.href),30000);
}
$('#saveModel').onclick=async()=>{
  if(!lab||!scene)return;
  pause();toggleTurn(false);
  const at={...state};
  const name='ECHO_'+String(active+1).padStart(2,'0')+'_'+Math.round(time*60)+'.glb';
  $('#saveModel').disabled=true;$('#wait').hidden=false;
  await new Promise(done=>setTimeout(done,50));
  try{
    const file=await snapshot(scene,at);
    save(name,new Blob([file],{type:'model/gltf-binary'}));
    notify('已导出当前帧的静态模型');
  }catch(e){console.error(e);notify('导出失败，请选择其他帧或刷新网页。');}
  finally{$('#saveModel').disabled=false;$('#wait').hidden=true;dirty=true;}
};
const modal=$('#prompts'),tabs=Array.from($('.choices').children);
$('#openPrompt').onclick=()=>{pause();modal.showModal();};
$('#closePrompt').onclick=()=>modal.close();
modal.onclick=e=>{const r=modal.getBoundingClientRect();if(e.target===modal && (e.clientX<r.left||e.clientX>r.right||e.clientY<r.top||e.clientY>r.bottom))modal.close();};
tabs.forEach((el,i)=>el.onclick=()=>{
  tabs.forEach((t,j)=>pressed(t,j===i));$('#prose').textContent=prompts[i];$('#prose').scrollTop=0;
});
tabs[0].click();
$('#copy').onclick=async()=>{
  const txt=$('#prose').textContent;
  let ok=false;
  try{await navigator.clipboard.writeText(txt);ok=true;}catch{
    const sel=getSelection();sel.removeAllRanges();
    const rng=document.createRange();rng.selectNodeContents($('#prose'));sel.addRange(rng);
    ok=document.execCommand('copy');if(ok)sel.removeAllRanges();
  }
  $('#copy').lastChild.textContent=ok?'已复制':'请手动复制';
  setTimeout(()=>$('#copy').lastChild.textContent='复制当前提示词',1700);
};
$('#textDownload').onclick=()=>save('ECHO-Prompts.txt',new Blob(['\ufeff',prompts.map((p,i)=>tabs[i].textContent+'\n\n'+p).join('\n\n———\n\n')],{type:'text/plain;charset=utf-8'}));
window.addEventListener('keydown',e=>{
  if(modal.open||e.metaKey||e.ctrlKey||e.altKey)return;
  if(e.code==='Escape')theater.classList.remove('expanded');
  if(e.code==='Space' && !e.repeat){e.preventDefault();togglePlay();}
  if(e.code==='KeyM')$('#volume').click();
  if(e.code==='KeyL')$('#loop').click();
  if(e.code==='KeyF')$('#fullscreen').click();
  if(e.target.tagName==='INPUT'&&e.target!==seek)return;
  if(e.key==='ArrowLeft'||e.key==='ArrowRight'){
    e.preventDefault();pause();jump((Math.round(time*60)+(e.key==='ArrowRight'?1:-1)*(e.shiftKey?60:1))/60);
  }
});
function animate(now){
  const dt=Math.min(.075,(now-prev)/1000);prev=now;
  if(!media.paused)timer(media.currentTime);
  if(lab&&turn&&!modal.open){state.orbit[0]+=.56*dt;dirty=true;}
  if(dirty)paint();
  requestAnimationFrame(animate);
}
layout();options();timer(0);requestAnimationFrame(animate);


