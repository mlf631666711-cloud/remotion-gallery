/* Six card studies. The same drawing function is used by the player and offline renderer. */
window.makeMotion=(canvas,assets,config)=>{
const W=1920,H=1080,c=canvas.getContext('2d',{alpha:false}),PI=Math.PI;
const clamp=x=>Math.max(0,Math.min(1,x)),lerp=(a,b,t)=>a+(b-a)*t;
function ease(a,b,t){let u=clamp((t-a)/(b-a));return u*u*u*(u*(u*6-15)+10)}
function easeOut(a,b,t){const u=clamp((t-a)/(b-a));return 1-(1-u)**4}
function land(a,b,t){const u=clamp((t-a)/(b-a));return ease(0,.86,u)+.026*Math.sin(PI*ease(.53,1,u))}
function span(a,b,d,t){return ease(a,a+d,t)*(1-ease(b-d,b,t))}
function box(x,y,w,h,r,fill){c.beginPath();c.roundRect(x,y,w,h,Math.max(0,r));if(fill){c.fillStyle=fill;c.fill()}}
function grad(x,y,X,Y,...colors){const g=c.createLinearGradient(x,y,X,Y);colors.forEach((v,i)=>g.addColorStop(i/(colors.length-1),v));return g}
function path(d,color){c.fillStyle=color;c.fill(new Path2D(d))}
const white='#fffdf7',paper='#f2efe6',ink='#1a1b1a',champ='#edd8b7',muted='#a5a39c';
const sans='"Noto Sans SC","Microsoft YaHei",Arial,sans-serif',mono='"Consolas","Courier New",monospace';
function text(v,x,y,size,color=white,weight=600,font=sans,tracking=0,align='left',width=1800){
 c.font=weight+' '+size+'px '+font;c.textAlign=align;c.letterSpacing=tracking+'px';c.fillStyle=color;c.fillText(v,x,y,width);c.letterSpacing='0px'
}
function mark(x,y,size,col=champ){c.save();c.translate(x,y);c.scale(size/44,size/44);path('M0 2h23l9 7H0zm0 13h40l4 4-4 4H0zm0 14h32l-9 7H0z',col);c.restore()}
function depth(x,y,w,h,r=28,amount=1){
 c.save();c.shadowColor='rgba(0,0,0,'+.48*amount+')';c.shadowOffsetY=22;c.shadowBlur=45;
 box(x,y,w,h,r,'#181816');c.restore()
}
function picture(im,x,y,w,h,z=1,cx=.5,cy=.5){
 const iw=im.videoWidth||im.naturalWidth||im.width,ih=im.videoHeight||im.naturalHeight||im.height;
 if(!iw||!ih)return;
 const k=Math.max(w/iw,h/ih)*z,sw=w/k,sh=h/k;
 c.drawImage(im,(iw-sw)*cx,(ih-sh)*cy,sw,sh,x,y,w,h)
}
function card(im,x,y,w,h,angle,light=1,shine=-2,r=.082){
 c.save();c.translate(x,y);c.rotate(angle);let R=Math.min(w*r,h*.11);
 depth(-w/2,-h/2,w,h,R);
 box(-w/2,-h/2,w,h,R);c.clip();picture(im,-w/2,-h/2,w,h);
 if(light<1){c.fillStyle='rgba(13,13,12,'+(1-light)+')';c.fillRect(-w/2,-h/2,w,h)}
 if(shine>-.95&&shine<1.1){
   let g=grad(w*shine-w*.24,0,w*shine+w*.24,-w*.14,'#ffffff00','#fffdf979','#ffffff00');
   c.fillStyle=g;c.fillRect(-w/2,-h/2,w,h)
 }
 c.restore()
}
const bg=document.createElement('canvas');bg.width=W;bg.height=H;
{
 const g=bg.getContext('2d');
 const pixels=g.createImageData(W,H);let seed=891;
 for(let y=0,k=0;y<H;y++)for(let x=0;x<W;x++){
  const u=x/W,v=y/H,z=.78*u+.65*v;
  const key=Math.exp(-4.35*(z-.07)**2-1.4*(u-.38)**2),rim=Math.exp(-18*(z-.26)**2-1.8*v*v);
  const b=Math.exp(-1.9*((1.6*(u-1.04))**2+(1.5*(v-1.24))**2));
  seed=(seed*1664525+1013904223)>>>0;const f=9+(seed/4294967296)*5;
  pixels.data[k++]=f+42*key+21*rim+32*b;pixels.data[k++]=f+39*key+18*rim+38*b;pixels.data[k++]=f+1.5+35*key+15*rim+45*b;pixels.data[k++]=255
 }
 g.putImageData(pixels,0,0)
}
function headings(idx,t){
 const a=ease(-.08,.28,t)*(idx===5?1:1-ease(4.64,4.97,t));
 if(a<=0)return;
 c.save();c.globalAlpha=a;
 c.fillStyle=grad(0,0,0,174,'#0707068f','#07070724','#07070600');c.fillRect(0,0,W,174);
 c.translate(0,-14*(1-a));
 text('0'+(idx+1),85,100,36,champ,700,mono,-.6);
 box(150,74,2,29,0,'#efede484');
 text(config.list[idx][0],178,101,32,white,600,sans,1);
 text(config.list[idx][1],345,100,27,'#f1eee5cb',500);
 mark(1502,66,45);text(config.gallery,1565,99,34,white,700,'Arial',-1.3,'left',275);
 c.restore()
}
const front=[7,3,4,2,0,1,6];
function opening(t){
 const turn=ease(1.88,2.82,t),wide=ease(2.35,3.42,t),expand=ease(3.02,4.20,t);
 for(let j of [0,6,1,5,2,4]){
   const n=j-3,k=Math.abs(n),f=land(.04+k*.055,1.23+k*.055,t);
   const exit=ease(1.9+.065*k,2.89+.065*k,t);
   if(exit>.999)continue;
   c.save();c.globalAlpha=1-ease(.78,1,exit);
   card(assets.cards[front[j]],960+Math.sin(n*.198)*1470*f,528+Math.pow(n,2)*23*f+120*(1-f)+820*exit,
      392,392*1.34,n*.171*f-(1-f)*.14,.91-k*.115,(t-.35-.11*k)*2.55-1);
   c.restore()
 }
 let up=land(.42,1.47,t),w=lerp(404+91*up,1344,wide),h=lerp(541+122*up,756,wide);
 w=lerp(w,W,expand);h=lerp(h,H,expand);
 const y=lerp(625-110*up,540,ease(1.76,3.11,t))-30*Math.sin(PI*turn);
 if(turn===0){card(assets.cards[2],960,y,w,h,-.11*(1-up),1,(t-.76)*2.04-1);return}
 // Perspective flip. Sample the sheet in strips with independent depths on each edge.
 const frame=turn<.5?assets.cards[2]:assets.video;
 const k=Math.abs(Math.cos(PI*turn)),s=Math.sin(PI*turn),step=4;
 if(k<.016){box(957,y-h/2,6,h,3,paper);return}
 const cos=k,sign=turn<.5?1:-1;
 const f=u=>1/(1+sign*s*(u-.5)*.37);
 const X=u=>960+(u-.5)*w*cos*f(u);
 const iw=frame.videoWidth||frame.width,ih=frame.videoHeight||frame.height;
 const sw=Math.min(iw,ih*w/h),sh=Math.min(ih,iw*h/w);
 c.save();
 const r=lerp(40,46,wide)*(1-expand);
 if(turn>=.9999||turn<=.0001){box(960-w/2,y-h/2,w,h,r);c.clip();picture(frame,960-w/2,y-h/2,w,h)}
 else{
  const count=Math.ceil(w*cos/step);
  const rr=r*clamp((k-.64)/.35);
  c.beginPath();
  const L=X(0),R=X(1),A=y-h*.5*f(0),B=y-h*.5*f(1),C=y+h*.5*f(1),D=y+h*.5*f(0);
  c.moveTo(L,A+rr);c.quadraticCurveTo(L,A,L+rr,A);c.lineTo(R-rr,B);c.quadraticCurveTo(R,B,R,B+rr);
  c.lineTo(R,C-rr);c.quadraticCurveTo(R,C,R-rr,C);c.lineTo(L+rr,D);c.quadraticCurveTo(L,D,L,D-rr);c.closePath();
  c.lineJoin='round';c.lineWidth=Math.min(8,s*9);c.strokeStyle='#c2b9a5';c.stroke();c.clip();
  for(let i=0;i<count;i++){
   const a=i/count,b=(i+1)/count,Hh=h*f((a+b)/2);
   c.drawImage(frame,(iw-sw)*.5+a*sw,(ih-sh)*.5,sw/count,sh,X(a),y-Hh/2-.5,X(b)-X(a)+.7,Hh+1)
  }
  c.fillStyle='rgba(0,0,0,'+s*.25+')';c.fillRect(0,0,W,H)
 }
 c.restore()
}
function chapters(t){
 let a=ease(1.12,1.93,t),b=ease(2.45,3.26,t);
 let selected=[1-a,a-b,b];
 const intro=ease(.01,.82,t),end=ease(3.83,4.89,t);
 const small=306,wide=1084,gap=22;
 let x=90;
 for(let i=0;i<3;i++){
  let v=selected[i],w=small+(wide-small)*v,xx=x,h=735,yy=184;
  x+=w+gap;
  if(i===0){xx*=intro;yy*=intro;w=lerp(W,w,intro);h=lerp(H,h,intro)}
  else xx+=(1-intro)*875;
  if(i===2){xx*=1-end;yy*=1-end;w=lerp(w,W,end);h=lerp(h,H,end)}
  else xx-=end*1780;
  const rad=35*intro*(1-end);
  c.save();box(xx,yy,w,h,rad);c.clip();
  picture(assets.stills[i],xx,yy,w,h,1.06-.06*v);
  c.fillStyle='rgba(8,10,10,'+(1-v)*.48+')';c.fillRect(xx,yy,w,h);
  c.globalAlpha=intro*(1-end);
  c.fillStyle=grad(0,yy+h*.56,0,yy+h,'#14120f00','#14120fd8');c.fillRect(xx,yy,w,h);
  text('0'+(i+1),xx+34,yy+h-120,50+v*31,champ,700,'Arial',-3);
  text(config.chapter[i],xx+34,yy+h-49,34+v*14,white,650,sans,0,'left',w-68);
  box(xx+34,yy+38,Math.max(0,w-68),4,2,'#ffffff58');
  box(xx+34,yy+38,Math.max(0,w-68)*ease(i*1.31,i*1.31+1.24,t),4,2,white);
  c.restore()
 }
}
function lowerThird(t){
 picture(assets.video,0,0,W,H);
 const a=land(.28,1.10,t)*(1-ease(4.24,4.87,t)),p=land(.66,1.51,t)*(1-ease(3.94,4.5,t));
 if(a<.002)return;
 c.save();c.translate(150-(1-a)*305,841+40*(1-a));
 const w=535*p;
 if(w>6){
  depth(0,-75,w,150,24,.68);
  box(0,-75,w,150,24,paper);c.save();c.clip();
  text(config.title,108-50*(1-p),-6,44,ink,800,sans,-1,'left',395);
  text(config.detail,108-50*(1-p),43,29,'#565248',600,sans,.6,'left',395);
  c.restore()
 }
 card(assets.cards[2],0,0,153,205,-.082-.34*(1-a),1,(t-.91)*2.36-1);
 c.restore()
}
function storyboard(t){
 let shrink=ease(.40,1.29,t),fan=land(1.12,2.27,t);
 const start=ease(2.24,3.4,t),last=ease(3.39,4.36,t);
 const sel=[1-start,start-last,last];
 if(!shrink){picture(assets.video,0,0,W,H);return}
 const labels=config.shots;
 const full=ease(4.25,5,t);
 const time=s=>String(Math.floor(s/60)).padStart(2,'0')+':'+String(Math.floor(s%60)).padStart(2,'0')+'.'+String(Math.floor(s*10)%10);
 let points=[0,1,2].sort((a,b)=>sel[a]-sel[b]);
 for(let j of points){
  if(j>0&&shrink<.82)continue;
  const g=sel[j],k=j-1;
  const f=j===2?full:0,w=lerp(lerp(1920,532,shrink),1708,f),h=lerp(lerp(1080,354,shrink),772,f);
  c.save();c.translate(960+581*k*fan*(1-f),lerp(540-69*shrink+45*(1-g)*fan+(1-fan)*j*8,547,f));
  c.rotate(k*.017*fan*(1-f)+.052*j*(1-fan));
  if(j>0)c.globalAlpha=ease(.82,1,shrink);
  if(j<2)c.globalAlpha*=1-full;
  const pad=14*shrink*(1-f);
  depth(-w/2-pad,-h/2-pad,w+2*pad,h+pad*2+110*shrink*(1-f),28*shrink,.88);
  box(-w/2-pad,-h/2-pad,w+2*pad,h+pad*2+110*shrink*(1-f),28*shrink,paper);
  c.save();box(-w/2,-h/2,w,h,lerp(16*shrink,32,f));c.clip();
  picture(j===0&&t<.8?assets.video:assets.stills[j+3],-w/2,-h/2,w,h,1+(.03+.036*g)*shrink*(1-f));
  c.restore();
  c.globalAlpha*=shrink*(1-f);
  text(labels[j],-w/2+13,h/2+74,39,ink,700,sans,0,'left',350);
  text(time(assets.times[j+3]),w/2-10,h/2+73,30,'#615c53',500,mono,0,'right');
  c.restore()
 }
 if(fan>0){
  c.save();c.globalAlpha=clamp(fan)*(1-ease(4.25,4.57,t));
  box(180,880,1560,2,1,'#ffffff4d');
  for(let i=0;i<3;i++){const x=379+i*581;box(x-4,874,8,14,1,'#b8b2a5')}
  const cursor=379+581*(start+last);
  box(cursor-18,872,36,18,9,champ);text('0'+(1+Math.round(start+last)),cursor,940,28,champ,700,mono,0,'center');
  c.restore()
 }
}
function compare(t,manual){
 const k=1-ease(4.43,5.1,t),w=1708,h=772;
 let x=106,y=161;
 c.save();c.translate(0,310*(1-k));c.globalAlpha=k;
 depth(x,y,w,h,32);
 box(x,y,w,h,32);c.clip();
 const q=manual!=null?manual:.80*ease(0,.93,t)-.53*ease(1.02,2.09,t)+.27*ease(2.3,3.38,t)-.58*ease(3.88,4.65,t);
 const edge=x+w*q;
 picture(assets.video,x,y,w,h);
 c.save();c.beginPath();c.rect(x,y,Math.max(0,w*q),h);c.clip();
 c.filter='grayscale(1)';picture(assets.video,x,y,w,h);c.restore();
 c.save();c.globalAlpha*=clamp((q-.15)*10)*clamp((1-q)*7);
 box(edge-2.5,y,5,h,0,white);
 box(edge-42,506,84,84,42,paper);
 c.save();c.translate(edge,548);
 path('M-24 0L-10 -12V12ZM24 0L10 -12V12Z',ink);c.restore();
 for(let j=0;j<2;j++){
  const xx=j?x+w-244:x+32;
  box(xx,y+30,212,64,13,'#131413cc');
  text(j?'B   原片色彩':'A   黑白预览',xx+106,y+73,29,white,600,sans,.4,'center')
 }
 c.restore();c.restore()
}


function ending(t){
 const appear=land(-.21,.70,t),open=land(.16,1.05,t),emit=ease(1.10,2.33,t);
 const x=960-443*emit, y=633-55*emit+627*(1-appear);
 c.save();c.translate(x,y);
 const fan=[0,4,3,7,6,1,5,2];
 const back='M-376 -115 L-376 -206 Q-376 -242 -341 -242 L-175 -242 Q-152 -242 -138 -225 L-106 -192 Q-90 -177 -54 -177 H343 Q376 -177 376 -142 V211 Q376 245 343 245 H-343 Q-376 245 -376 211 Z';
 c.save();c.shadowColor='#00000088';c.shadowBlur=67;c.shadowOffsetY=34;
 path(back,grad(-360,-170,370,200,'#c9ae81','#af8e63','#be975e'));c.restore();
 for(let i=0;i<8;i++){
  const d=[-3.5,3.5,-2.5,2.5,-1.5,1.5,-.5,.5][i];
  const move=land(.81+i*.116,1.78+i*.116,t);
  const w=lerp(294,215,clamp(move));
  if(open>.001)card(assets.cards[fan[i]],d*(191*open*(1-move)+57*move),-215*open+32*d*d*open*(1-move)+282*move-99*Math.sin(move*PI),w,1.34*w,d*(.104*(1-move)+.025),.98,(t-1.27-i*.086)*2.4-1)
 }
 const rise=land(2.64,3.44,t);
 if(rise>0){
   for(const j of [0,1]){
    const a=land(2.58+j*.154,3.46+j*.154,t);
    c.save();c.translate(-127+j*218,48-207*a);c.rotate(j?.116:-.125);
    depth(-195,-179,390,355,20,.47);
    box(-195,-179,390,355,20,j?'#e1eee0':'#f8f5ee');
    text(j?'</>':'Aa',-160,-93,58,j?'#39604f':'#86472c',700,j?mono:'Georgia',-3);
    text(j?'动画源码':'提示词',-160,-33,34,ink,600);
    c.restore()
   }
 }
 const face='M-386 -102 Q-386 -151 -343 -151 H-91 Q-64 -151 -51 -134 L-17 -105 Q-4 -92 21 -92 H344 Q386 -92 386 -52 V224 Q386 265 345 265 H-345 Q-386 265 -386 224Z';
 c.save();c.shadowColor='#25160963';c.shadowOffsetY=-12;c.shadowBlur=19;
 path(face,grad(-174,-135,87,252,'#f4dfb9','#dfc396','#d2ad7b'));c.restore();
 c.strokeStyle='#fff5df85';c.lineWidth=2;c.stroke(new Path2D(face));
 mark(-306,73,82,'#6d4b30');text(config.gallery,-195,130,48,'#644529',700,'Arial',-1.7,'left',500);
 c.restore();
 const tx=990;
 c.save();
 const l=ease(1.43,2.16,t);
 c.globalAlpha=l;text(config.line1,tx,450+(1-l)*53,98,white,700,sans,-1.7,'left',818);
 const m=ease(1.71,2.52,t);
 c.globalAlpha=m;text(config.line2,tx,579+(1-m)*53,98,champ,700,sans,-1.7,'left',820);
 c.globalAlpha=ease(2.27,2.97,t);box(tx+3,658,796,2,1,'#ffffff38');
 text(config.address,tx+3,727,30,white,500,mono,-.43,'left',806);
 c.restore()
}
function videoAt(t){
 if(t<2.34)return 2;
 if(t<5)return 2+(t-2.34)*.625;
 if(t<10)return config.shotsAt[2];
 if(t<15)return lerp(config.shotsAt[2],11,(t-10)/5);
 if(t<15.8)return t-4;
 if(t<20)return config.shotsAt[5];
 if(t<25)return config.shotsAt[5]+(t-20)*.91;
 return null;
}
const modes=[opening,chapters,lowerThird,storyboard,compare,ending];
return {videoAt,draw(time,{manual=null,labels=true}={}){
 const t=Math.max(0,Math.min(29.9999,time)),i=Math.floor(t/5);
 c.setTransform(canvas.width/W,0,0,canvas.height/H,0,0);
 c.imageSmoothingQuality='high';c.globalAlpha=1;c.filter='none';
 c.drawImage(bg,0,0);
 c.save();modes[i](t-i*5,manual);c.restore();
 if(labels)headings(i,t-i*5)
}}
};
