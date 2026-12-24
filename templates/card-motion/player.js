(()=> {
'use strict';
const $=s=>document.querySelector(s),cfg=window.CARD_CONFIG,canvas=$('canvas');
const src=n=>window.EMBED?.[n]||'media/'+n;
const load=async url=>{const im=new Image();im.src=url;await im.decode();return im};
const audio=new Audio(src('music.mp3'));
const assets={stills:[],times:[]};
let view,playing=false,sound=false,frame=0,epoch=0,chosen=-1,drag=null,duration=30,upload=false,startAt=0;
const now=()=>performance.now()/1000;
const once=(el,n)=>new Promise((ok,fail)=>{
 function ready(){clean();ok()} function bad(){clean();fail(Error('无法读取素材，请换用浏览器可播放的文件。'))}
 function clean(){el.removeEventListener(n,ready);el.removeEventListener('error',bad)}
 el.addEventListener(n,ready);el.addEventListener('error',bad)
});
async function seek(v,t){
 const sec=Math.min(v.duration-.001,Math.max(0,t));
 if(!v.seeking&&v.readyState>=2&&Math.abs(v.currentTime-sec)<.0001)return;
 const event=once(v,'seeked');v.currentTime=sec;await event
}
async function media(url){
 const v=document.createElement('video');v.muted=true;v.playsInline=true;v.preload='auto';
 const event=once(v,'loadeddata');v.src=url;await event;
 const stills=[],times=cfg.shotsAt.map(x=>x*v.duration/cfg.filmDuration);
 for(let time of times){
  await seek(v,time);
  const cv=document.createElement('canvas');cv.width=Math.min(1500,v.videoWidth);cv.height=Math.round(cv.width*v.videoHeight/v.videoWidth);
  cv.getContext('2d').drawImage(v,0,0,cv.width,cv.height);stills.push(cv)
 }
 await seek(v,2*v.duration/cfg.filmDuration);
 if(assets.video){
   assets.video.pause();
   if(assets.video.src.startsWith('blob:'))URL.revokeObjectURL(assets.video.src)
  }
  if(location.hash!=='#render')v.addEventListener('seeked',repaint);
  Object.assign(assets,{video:v,stills,times});
}
const ui={
 buttons:cfg.list.map((row,i)=>{
   const el=document.createElement('button');
   el.innerHTML='<small>0'+(i+1)+'</small><span>'+row[0]+'</span>';
   el.onclick=()=>{select(i*5);start()};$('.rail').appendChild(el);return el}),
 update(){
  const i=Math.min(5,Math.floor(frame/5)),row=cfg.list[i];
  if(chosen!==i){
    chosen=i;$("#script").hidden=true;ui.buttons.forEach((b,j)=>{b.setAttribute('aria-pressed',j===i?'true':'false')});
    $('#mode').textContent=row[1];$('#use').textContent=row[2];$('#how').textContent=row[3]+(i===4?' 拖动画面可控制分界线。':'');
    canvas.style.cursor=i===4?'ew-resize':'pointer';$('#copy').textContent='复制动效提示词';
  }
  $('#time').textContent='00:'+String(Math.floor(frame)).padStart(2,'0')+' / 00:30';
  $('#seek').value=frame;$('#seek').style.setProperty('--p',(frame/30*100)+'%');
  $('#play').textContent=playing?'暂停':frame>29.97?'重播':'播放';
  $('#audio').textContent=sound?'关闭声音':'开启声音'
 }
};
function videoTime(t){const n=view.videoAt(t);return n===null?null:n*assets.video.duration/cfg.filmDuration}
const repaint=()=>{if(!playing&&view&&!upload)view.draw(frame,flags())};
const flags=()=>({labels:$('#label').checked,manual:drag});
async function fixed(t,label=true){
 const when=videoTime(t);
 if(when!==null)await seek(assets.video,when);
 view.draw(t,{labels:label})
}
function sync(){
 const v=assets.video,at=videoTime(frame);
 const moving=playing&&((frame>2.34&&frame<5)||(frame>=10&&frame<15.8)||(frame>=20&&frame<25));
 if(at!==null&&!v.seeking&&Math.abs(v.currentTime-at)>(moving?.09:.005))v.currentTime=at;
 if(moving){
  v.playbackRate=Math.max(.25,Math.min(4,(frame<5?.625:frame<15?(11-cfg.shotsAt[2])/5:frame>=20?.91:1)*v.duration/cfg.filmDuration));
  if(v.paused&&!v.seeking)v.play().catch(()=>{})
 }else if(!v.paused)v.pause();
 view.draw(frame,flags());ui.update()
}
function pause(){
 playing=false;audio.pause();assets.video?.pause();ui.update()
}
function select(t){
 if(!view||upload)return;
 frame=Math.max(0,Math.min(duration,t));epoch=now()-frame;audio.currentTime=frame;drag=null;
 sync()
}
function start(){
 if(!view||upload)return;
 if(frame>=29.98)select(0);
 playing=true;epoch=now()-frame;
 if(sound){audio.currentTime=frame;audio.play().catch(()=>{if(playing)sound=false})}
 sync()
}
function loop(){
 if(playing&&!upload){
   frame=Math.min(duration,sound&&!audio.paused?audio.currentTime:now()-epoch);
   if(frame>=duration-.004){frame=duration;pause()}
   sync()
 }
 requestAnimationFrame(loop)
}
$('#play').onclick=()=>playing?pause():start();
$('#audio').onclick=()=>{sound=!sound;if(sound){if(!playing)start();else{audio.currentTime=frame;audio.play().catch(()=>sound=false)}}else{epoch=now()-frame;audio.pause()}ui.update()};
$('#seek').oninput=e=>select(+e.target.value);
$('#label').onchange=()=>sync();
$('#screen').onclick=()=>{if(document.fullscreenElement)document.exitFullscreen();else if(canvas.requestFullscreen)canvas.requestFullscreen()};
canvas.onpointerdown=e=>{
 if(chosen!==4){$('#play').click();return}
 pause();if(frame<20.2||frame>24.2)select(22.56);canvas.setPointerCapture(e.pointerId);adjust(e)
};
function adjust(e){let r=canvas.getBoundingClientRect();drag=Math.max(.08,Math.min(.92,((e.clientX-r.x)*1920/r.width-106)/1708));view.draw(frame,flags())}
canvas.onpointermove=e=>{if(chosen===4&&canvas.hasPointerCapture(e.pointerId))adjust(e)};
const studio=$('#studio'), topic=$('#topic'), edition=$('#edition'), draft=$('#draft');
const examples=[window.PRODUCT_TESTS,window.DIRECTIONS], edits=new Map();
let category=0, selected=[1,0], key='', original='';
async function writeClipboard(s,container){
 try{await navigator.clipboard.writeText(s);return true}catch{
  const ta=document.createElement('textarea');
  ta.value=s;ta.style.cssText='position:fixed;inset:0;opacity:0';
  container.append(ta);ta.select();
  try{return document.execCommand('copy')}catch{return false}finally{ta.remove()}
 }
}
$('#copy').onclick=async()=>{
 if(chosen<0)return;
 const s=window.DIRECTIONS[chosen+1].prompt;
 const ok=await writeClipboard(s,document.body);
 if(!ok){$('#script').textContent=s;$('#script').hidden=false}
 $('#copy').textContent=ok?'已复制':'请选中下方文本复制'
};
function updateEditor(){
 $('#resetDraft').disabled=draft.value===original;
 $('#saveDraft').disabled=!draft.value.trim();
 $('#saveDraft').textContent='复制提示词'
}
function fillEditor(){
 const n=Number(topic.value);
 selected[category]=n; key=[category,n,edition.value].join('/');
 original=examples[category][n][edition.value];
 draft.value=edits.get(key)??original;
 draft.scrollTop=0;updateEditor()
}
function group(index){
 category=index;
 $('#productTab').setAttribute('aria-pressed',String(index===0));
 $('#motionTab').setAttribute('aria-pressed',String(index===1));
 topic.replaceChildren(...examples[index].map((m,n)=>new Option(m.title,n)));
 topic.value=String(selected[index]);
 edition.options[0].text=index?'动效需求':'人工提示词';
 edition.options[1].text=index?'制作参考':'拆解提示词';
 fillEditor()
}
$('#openDraft').onclick=()=>{
 pause();selected[1]=Math.max(0,chosen+1);edition.value='prompt';
 group(1);studio.showModal()
};
$('#exitDraft').onclick=()=>studio.close();
$('#productTab').onclick=()=>group(0);
$('#motionTab').onclick=()=>group(1);
topic.onchange=edition.onchange=fillEditor;
draft.oninput=()=>{
 if(draft.value===original)edits.delete(key);else edits.set(key,draft.value);
 updateEditor()
};
$('#resetDraft').onclick=()=>{edits.delete(key);fillEditor()};
$('#saveDraft').onclick=async()=>{
 const id=key, value=draft.value;
 const ok=await writeClipboard(value,studio);
 if(key!==id||value!==draft.value)return;
 if(!ok){draft.focus();draft.select()}
 $('#saveDraft').textContent=ok?'已复制':'请手动复制'
};
document.addEventListener('visibilitychange',()=>{if(document.hidden&&playing)pause()});
addEventListener('keydown',e=>{
 if(studio.open||e.target.closest('input,button,textarea,select,summary'))return;
 if(e.key===' '){e.preventDefault();$('#play').click()}
 if(/^[1-6]$/.test(e.key)){ui.buttons[+e.key-1].click()}
});
async function boot(){
 assets.cards=await Promise.all(Array.from({length:8},(_,i)=>load(src('card-'+i+'.webp'))));
 await media(src('moka.mp4'));view=window.makeMotion(canvas,assets,cfg);
 window.at=fixed;window.ready=true;$('#loading').hidden=true;
 if(location.hash==='#render'){await fixed(0);return}
 canvas.width=1440;canvas.height=810;
 $('#title').value=cfg.title;$('#detail').value=cfg.detail;
 $('#title').oninput=e=>{cfg.title=e.target.value;repaint()};
 $('#detail').oninput=e=>{cfg.detail=e.target.value;repaint()};
 $('#still').onchange=async e=>{
  const file=e.target.files[0];if(!file)return;
  const url=URL.createObjectURL(file);pause();
  try{assets.cards[2]=await load(url);select(.97);start()}catch{$('#msg').textContent='无法打开图片。'}finally{URL.revokeObjectURL(url)}
 };
 $('#film').onchange=async e=>{
  const file=e.target.files[0];if(!file||upload)return;
  const url=URL.createObjectURL(file);pause();upload=true;$('#msg').textContent='正在提取章节画面…';
  try{
   await media(url);upload=false;cfg.chapter=['第一章','第二章','第三章'];cfg.shots=['镜头 01','镜头 02','镜头 03'];
   $('#msg').textContent='已在本地试播。修改下方文字，关闭或刷新页面即恢复。';select(0);start()
  }catch(err){$('#msg').textContent=err.message;upload=false}
 };
 const scene=Number(new URLSearchParams(location.search).get('scene'));
 const offset=Number.isInteger(scene)&&scene>=1&&scene<=6?(scene-1)*5:0;
 if(matchMedia('(prefers-reduced-motion: reduce)').matches)select(offset+1.62);
 else {select(offset);start()}
 requestAnimationFrame(loop)
}
boot().catch(err=>{$('#loading').textContent='请使用 Chrome 或 Edge 打开完整文件。';console.error(err)})
})();
