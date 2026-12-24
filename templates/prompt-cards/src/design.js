async (row,i,obj,mode,quality=2)=>{
 const [slug,brand,headline,category,id,hue,tint,hero,start,brief]=row;
 const warm='#'+tint, col='#'+hue,ink='#141516';
 const canvas=document.createElement('canvas');
 const mobile=mode==='pullV'||mode==='hudV';
 const [w,h]=mobile?(mode==='pullV'?[842,740]:[900,1600]):mode==='cover'?[500,670]:mode==='pull'?[1210,716]:[1920,1080];
 canvas.width=w*quality;canvas.height=h*quality;
 const c=canvas.getContext('2d');
 c.scale(quality,quality);
 const round=(x,y,w,h,r,color)=>{c.beginPath();c.roundRect(x,y,w,h,r);c.fillStyle=color;c.fill()};
 const dot=(x,y,r,fill)=>{c.fillStyle=fill;c.beginPath();c.arc(x,y,r,0,Math.PI*2);c.fill()};
 const path=(d,color)=>{c.fillStyle=color;c.fill(new Path2D(d))};
 const font=(weight,size,fam)=>{c.font=weight+' '+size+'px '+(fam||'"Noto Sans SC","Microsoft YaHei",Arial,sans-serif')};
 const txt=(s,x,y,color=ink,spacing=0,align='left')=>{c.fillStyle=color;c.textAlign=align;c.letterSpacing=spacing+'px';c.fillText(s,x,y);c.letterSpacing='0px'};
 const gradient=(x,y,X,Y,...colors)=>{let g=c.createLinearGradient(x,y,X,Y);colors.forEach((v,j)=>g.addColorStop(j/(colors.length-1),v));return g};
 const mark=(x,y,rad,fill)=>{
   c.save();c.translate(x,y);c.scale(rad/30,rad/30);
   if(i===0){for(let n=0;n<5;n++){let H=[14,34,52,28,14][n];round(-27+n*12,-H/2,6,H,4,fill)}}
   if(i===1)path('M-2 -27 L-24 6 L-3 6 L-9 29 L26 -10 L5 -10 L15 -27Z',fill);
   if(i===2){for(let n=0;n<6;n++){dot(0,-16,11,fill);c.rotate(Math.PI/3)}dot(0,0,7,'#fcfcf8')}
   if(i===3){for(let n=-2;n<3;n++)for(let k=-2;k<3;k++){if(Math.abs(n)+Math.abs(k)<=3)dot(n*11,k*11,4.2,fill)}}
   if(i===4){c.strokeStyle=fill;c.lineWidth=3.3;c.lineCap='round';for(let n=0;n<3;n++)c.stroke(new Path2D('M-26 '+(7+n*7)+' Q-12 '+(-4+n*7)+' -6 '+(-16+n*7)+' Q 2 '+(-34+n*7)+' 10 '+(-10+n*7)+' Q 18 '+(6+n*7)+' 26 '+(6+n*7)))}
   if(i===5){dot(0,0,26,fill);dot(0,0,18,'#fffaf4');dot(0,0,14,fill);dot(0,0,4,'#fffaf4')}
   if(i===6){for(let n=0;n<3;n++){for(let k=0;k<5;k++)round(-24+k*10,-18+n*15+Math.round(Math.cos(k*1.48)*7),9,8,0,fill)}}
   if(i===7){for(let n=0;n<12;n++){round(-3.5,5,7,22,1,fill);c.rotate(Math.PI/6)}}
   c.restore()
 };
 const mono='"Consolas",monospace';
 if(mode==='cover'){
  const bg=['#e7e8da','#fff0c6','#ebebd7','#dfe3ea','#d9d8c8','#e3e6ef','#eae4fa','#d1e0ff'][i];
  round(0,0,w,h,0,gradient(30,0,260,h,'#fffefa',bg,'#faf9f6'));
  const sky=c.createRadialGradient(168,120,10,250,300,420);sky.addColorStop(0,'#ffffff88');sky.addColorStop(1,'#ffffff00');round(0,0,w,h,0,sky);
  mark(436,69,29,col);
  const sizes=[88,70,73,70,63,81,58,77];
  const names=['tiko.','ZAP! 01','MOKA','PRISM','山 岚','Melo','夜航 FM','ECHO'];
  const fam=i===4?'SimSun,serif':i===6?'"Noto Sans SC","Microsoft YaHei"':'"Arial Black",Arial,sans-serif';
  font((i===1?'italic ':'')+(i===4?'700':'900'),sizes[i],fam);
  let title=names[i];
  txt(title,33,92,ink,i===4?-1:i===6?-2:-sizes[i]*.067);
  if(i===2||i===3){
   c.letterSpacing=-sizes[i]*.067+'px';const left=c.measureText(title).width+47;c.letterSpacing='0px';font('bold',30,'Arial');txt(i===2?'MINI':'01',left,65,ink,-1.7)
  }
  font('600',22);txt(category,40,133,'#3c3e40',1);
  let spot=c.createRadialGradient(251,341,1,251,341,230);spot.addColorStop(0,warm+'65');spot.addColorStop(1,warm+'00');round(0,0,w,h,0,spot);
  const im=new Image();im.src=obj;await im.decode();
  const ww=[434,358,413,395,400,411,404,414][i];
  const hh=[360,402,365,385,347,375,375,359][i];
  let a=Math.min(ww/im.width,hh/im.height);
  const W=im.width*a,H=im.height*a;
  const y=[342,329,339,333,349,337,333,337][i];
  c.save();c.translate(250,529);c.scale(1,.118);
  const shadow=c.createRadialGradient(0,0,0,0,0,Math.max(93,W*.51));shadow.addColorStop(0,'#24243646');shadow.addColorStop(.46,'#22222b20');shadow.addColorStop(1,'#23232a00');
  round(-242,-242,484,484,0,shadow);c.restore();
  c.save();c.translate(250,y);
  c.shadowColor='#1d21372a'; c.shadowOffsetX=5*quality;c.shadowOffsetY=13*quality;c.shadowBlur=19*quality;c.drawImage(im,-W/2,-H/2,W,H);
  c.restore();
  font('bold',20,mono);txt(brief.number+'  /  '+['30','30','24','16','30','38','32','30'][i]+' SEC',39,586,'#5b5d60',.65);
  font('750',i===0?30:33);txt(headline,36,637,ink,-.8);
  dot(422,607,42,ink);
  c.lineCap='round';c.lineJoin='round';c.lineWidth=5;c.strokeStyle='#fff';c.stroke(new Path2D('M407 622L437 592M412 592L437 592L437 617'));
 }
 if(mode==='pull'||mode==='pullV'){
  round(0,0,w,h,0,gradient(120,0,620,h,'#fffefa','#f7f5ef','#eae8e2'));
  if(mobile){
    round(0,0,w,124,0,gradient(0,20,0,138,'#26180514','#26180500'));

  }else round(0,0,205,h,0,gradient(70,0,177,0,'#1b171536','#19130c0b','#2d2d3900'));
  const {style,human}=brief;
  const lx=mobile?46:130;
  const tx=mobile?448:675,ty=mobile?82:33,vw=mobile?352:496,vh=vw*9/16;
  const mid=ty+vh*.5;
  const maxWidth=mobile?754:1038;
  round(tx,ty,vw,vh,22,'#242522');
  const c1=mobile?mid-40:mid-70;
  mark(lx+19,c1,20,col);
  font('600',mobile?22:25);txt('人工提示词',lx+56,c1+9,'#605b54',1.8);
  let headlineSize=mobile?41:54;
  while(headlineSize>28){font(780,headlineSize);if(c.measureText(style).width<=tx-lx-20)break;headlineSize--}
  txt(style,lx-2,mid+(mobile?27:25),ink,-.9);
  font(500,mobile?19:25,mono);txt(brief.number+'   /   08',lx,mid+(mobile?68:92),'#686359',1.1);
  round(lx,ty+vh+21,maxWidth,1.4,0,'#bcb9b1');
  function wrap(line){
   const tokens=line.match(/(?:[A-Za-z0-9][A-Za-z0-9.\-~!]*|.)[，。！？：、）」】）]*/gu)||[];
   const lines=[];let row='';
   for(const v of tokens){
    if(c.measureText(row+v).width>maxWidth-8&&row){
     if(/^[。，！？：、）」】）]/.test(v)||/[（「【]$/.test(row)){
       let end=row.slice(-1);row=row.slice(0,-1);lines.push(row);row=end+v;
     }else {lines.push(row);row=v.trimStart()}
    }else row+=v;
   }
   if(row)lines.push(row);
   return lines
  }
  const startY=ty+vh+41,limit=h-startY-(mobile?23:31);
  let body=mobile?31:36,groups,lh,total;
  for(;;){
    font('500',body);
    groups=human.split(/\n+/).map(wrap);
    lh=body*(mobile?1.43:1.46);
    total=groups.flat().length*lh+(groups.length-1)*6;
    if(total<limit||body<=21.5)break;body-=.5
  }
  if(total>limit)throw Error('too long '+brief.slug)
  let y=startY+body+Math.min(14,(limit-total)*.18);
  for(const rows of groups){
   for(const row of rows){font(500,body);txt(row,lx,y,ink);y+=lh}
   y+=6
  }


 }
 if(mode==='hud'||mode==='hudV'){
  if(mobile)c.translate(-32,-12);
  c.save();c.translate(83,64);c.scale(1.08,1.08);path('M0 2h23l9 7H0zm0 13h40l4 4-4 4H0zm0 14h32l-9 7H0z','#e7d5b8');c.restore();
  font('bold',34,'Arial');txt('Remotion Gallery',146,97,'#f9f8f4',-1.3);
  if(mobile)c.translate(-957,0);
  font(600,27);txt('人工提示词',1560,95,'#eeebe6',.8);
  font('bold',28,mono);txt(brief.number,1737,96,'#f7e4c3');txt('/ 08',1781,96,'#b9b6b1');
 }
 return canvas.toDataURL('image/png').split(',')[1]
}
