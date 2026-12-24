// Units are 1920x1080 design pixels. The center coordinate moves along a circular rail.
(() => {
 const tau = Math.PI*2;
 const clamp=x=>Math.max(0,Math.min(1,x));
 const smooth=x=>{x=clamp(x);return x*x*(3-2*x)};
 const s=(a,b,t)=>smooth((t-a)/(b-a));
 const mix=(a,b,t)=>a+(b-a)*t;
 const mod=(v,k=8)=>(v%k+k)%k;
 const near=x=>mod(x+4)-4;
 const sweep=(x)=>{let u=clamp(x);return u*u*u*(10+u*(-15+6*u))};
 const slide=(u,k=.045)=>{
   u=clamp(u);
   return sweep(u*1.26)+k*Math.sin(Math.PI*s(.54,1,u))*s(.54,.72,u);
 };
 const duration=52;
 // The eighth sheet returns fully before the eight covers fan out and fold into the brand mark.
 function phase(t){
   if(t>=47.74)return {j:7,u:t-42,big:false};
   let j=Math.floor((t+.18)/6),u=t-6*j;
   let big=mod(j)===0;
   return {j,u,big};
 }
 function position(t,delay=0) {
   const {j,u,big}=phase(t);
   let v=u-delay*s(-.18,.06,u);
   if(u>1.45)return j;
   let p=big?slide((v+.095)/1.32,.005):slide((v+.013)/.79,.031);
   if(big)return j-9+9*p;
   return j-1+p;
 }
 function closing(t,portrait,layer,d){
   const C=portrait?450:960, Y=portrait?800:540, r=Math.abs(d);
   const rank=d===0?0:Math.max(1,2*r-(d<0?1:0));
   const j=d+.5;
   const fan=sweep((t-47.78-r*.022)/.68);
   const gather=sweep((t-48.52-(7-rank)*.043)/.55);
   const a=j*(portrait?.153:.113);
   const spread=portrait?355:1730;
   const fanX=C+spread*Math.sin(a);
   const fanY=Y-(portrait?25:56)+spread*(1-Math.cos(a))+(portrait?120:0)*a*a;
   const breathe=Math.sin(Math.PI*gather);
   // Staggered edge capture. Eight leaves settle into three aligned tiers.
   const tier=Math.min(rank,2);
   const fold=sweep((t-49.12-(2-tier)*.035)/.586);
   const set=sweep((t-49.74)/.735);
   const punch=Math.sin(Math.PI*s(49.59,49.97,t))**2;
   const m=mix(portrait?5.72:4.92,portrait?4.64:2.72,set)*(1+.035*punch);
   const markX=C+(portrait?0:-389)*set;
   const markY=Y-(portrait?83:4)*set;
   const W=tier===1?44:32, H=tier===1?8:7;
   const tipX=markX+(.5*W-22)*m;
   const tipY=markY+13.5*(tier-1)*m;
   const cardW=mix(mix(layer.w,portrait?307:312,fan),portrait?395:362,gather);
   const x=mix(mix(layer.x,fanX,fan),C+Math.sign(d)*Math.min(r,2)*5,gather);
   const y=mix(mix(layer.y,fanY,fan),Y+4*rank,gather)-breathe*(40+r*8);
   layer.x=mix(x,tipX,fold);layer.y=mix(y,tipY,fold);
   layer.a=mix(mix(mix(layer.a,a,fan),d*.009,gather)-.08*Math.sign(d)*breathe,0,fold);
   layer.w=mix(cardW,m*W,fold);
   layer.h=mix(cardW*1.34,m*H,fold);
   layer.light=mix(mix(layer.light,1-.022*rank,fan),1,fold);
   layer.blur*=1-fan;layer.shine=3;
   layer.opacity=rank>2?1-s(49.18,49.36,t):1;
   layer.z=5-rank;
   layer.tier=tier;layer.fold=fold;layer.glint=(t-49.57)/.55;
 }
 function scene(t,manual=null,portrait=false){
   const {j,u,big}=phase(t);
   const moving=manual!=null;
   const ending=!moving&&t>=47.78;
   const hud=moving?1:1-s(47.59,48.17,t);
   const n=moving?manual.cursor:position(t);
   const track=Math.round(n);
   const active=mod(track);
   const enter=big?1.36:1.22;
   const ext=moving?manual.pull: (slide((u-enter)/.65,.014)-sweep((u-5.25)/.53));
   const gleam=moving?manual.shine:(u-(big?.99:.50))/.75;
   const clip=moving?manual.clip:Math.max(0,u-enter-.1);
   const width=portrait?900:1920,height=portrait?1600:1080;
   const layers=[];
   const soften=s(0,.75,ext);
   const float=2.7*Math.cos(t*tau/3);
   for(let k=0;k<8;k++){
     let di=near(n-k);
     if(!ending&&Math.abs(di)>3.03)continue;
     const lag=di*(big?.013:.037);
     const d=moving?di+manual.dragLag*di:near(position(t,lag)-k);
     let gap=Math.abs(d);
     if(!ending&&gap>2.95)continue;
     const a=d*.224;
     const focus=1-s(.08,.89,gap);
     const chosen=k===active;
     const o=chosen?ext:0;
     const other=chosen?0:soften;
     let x=width*.5+2525*Math.sin(a),y=(portrait?812:569)+2525*(1-Math.cos(a))-focus*42;
     x+=Math.sign(d)*122*other;
     y+=34*other+float*(.55+.45*focus);
     let scale=(.954+focus*.046)*(1-other*.035);
     let angle=a+.019*Math.sin(Math.PI*d)*Math.exp(-gap);
     const fast=(!moving && big)?s(.02,.24,u)*(1-s(.63,.88,u)):0;
     const bright=(.365+.635*focus*(1-.89*fast)-.056*Math.min(1,Math.max(0,gap-1)))*(1-.465*other);
     const blur=(1-focus)*Math.min(10,4.6+2.15*gap)+other*6+fast*4;
     if(portrait){
       x=450+(x-450)*1.075;angle*=1.23;
       scale*=1.16;
       y+=-336*o;
       scale*=1-.265*o;angle-=.024*o;
     }else{
       x-=590*o; y-=4*o;
       angle-=.031*o+.043*Math.sin(Math.PI*o);
       scale*=1+.039*o;
     }
     const priority=focus*4-gap+(chosen?.02:0);
     if(o>.001){
       let px,py,pa,mask;
       if(!portrait){
         const edge=x+scale*250-34+o*1183;
         px=edge-605;py=525+float*.75+Math.sin(o*Math.PI)*23;
         pa=Math.sin(o*Math.PI)*.047;
         mask=x-190;
       }else{
         px=450;py=y+335*scale-370-59+o*760;pa=.013*Math.sin(o*Math.PI);mask=-(y+335*scale-56);
       }
       layers.push({kind:2,i:k,x:px,y:py,w:portrait?842:1210,h:portrait?740:716,a:pa,light:1,blur:0,
          opacity:s(.03,.18,o),shine:3,z:priority-.35,mask,open:o,clip});
     }
     layers.push({kind:1,i:k,x,y,w:500*scale,h:670*scale,a:angle,light:bright,blur,opacity:1,shine:chosen?gleam:3,z:priority,mask:0,open:o,clip:0});
     if(ending){
       const layer=layers[layers.length-1];
       closing(t,portrait,layer,d);
       if(layer.opacity===0)layers.pop();
     }
   }
   if(ending&&t>49.78){
     const reveal=sweep((t-49.78)/.87);
     const travel=sweep((t-49.78)/.78);
     const w=portrait?715:739;
     const x=width/2+(portrait?0:85+438*(1-sweep((t-49.74)/.735)));
     const y=height/2+(portrait?107:0)+(1-travel)*(portrait?46:8);
     layers.push({kind:4,i:7,x,y,w,h:w/6.4,a:0,light:1,blur:0,opacity:s(49.9,50.29,t),
       shine:3,z:8,mask:0,open:0,clip:0,reveal:portrait?reveal:sweep((t-49.90)/.81)});
   }
   layers.sort((a,b)=>a.z-b.z);
   return {layers,hud,ending,active,badge:!moving&&big?0:active,ext,u,t,clip,width,height,progress:moving?manual.p:(u<.27&&active!==mod(j)&&!big?1:clamp(u/5.8))};
 }
 globalThis.Paper={duration,scene,s,clamp,near,mod,sweep,slide,position,phase};
})();
