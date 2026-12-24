import {build} from 'esbuild';
import fs from 'node:fs';
const read=file=>fs.readFileSync(file,'utf8').trim();
const data=(file,mime)=>'data:'+mime+';base64,'+fs.readFileSync('assets/'+file).toString('base64');
const prompts=read('PROMPTS.md').split(/^## .+$/gm).slice(1).map(s=>s.trim());
if(prompts.length!==2)throw Error('Expected human and breakdown prompts in PROMPTS.md');
const template=read('src/page.html').replace('/* STYLES */',()=>read('src/style.css'));
const license=read('node_modules/three/LICENSE').replaceAll('--','—');
const resources={reel:data('reel.webp','image/webp'),cover:data('cover.webp','image/webp')};
for (const mode of ['site','portable','lite']){
  const lite=mode==='lite';
  const files={...resources,...(lite?{sound:data('score.mp3','audio/mpeg')}:{film:mode==='site'?'./film.mp4':'data:video/mp4;base64,'+fs.readFileSync('film.mp4').toString('base64')})};
  const bundle=await build({entryPoints:['src/app.js'],bundle:true,minify:true,legalComments:'inline',format:'iife',
    target:'es2022',loader:{'.glsl':'text'},write:false,plugins:[{name:'assets',setup(b){
      b.onResolve({filter:/assets\.generated\.js$/},()=>({path:'inline',namespace:'data'}));
      b.onLoad({filter:/.*/,namespace:'data'},()=>({contents:'export const data='+JSON.stringify(files)+';export const prompts='+JSON.stringify(prompts)+';'}));
    }}]});
  const js=bundle.outputFiles[0].text.replace(/<\/script/gi,'<\\/script');
  const out=mode==='site'?'index.html':(lite?'ECHO-Realtime.html':'ECHO-Demo.html');
  const siteNav = out === "index.html" ? '<script src="../../gallery/back.js" defer></script>' : "";
  fs.writeFileSync(out,template.replace('</head>',siteNav+'</head>').replace('/* BUNDLE */',()=>js)+'\n<!-- Three.js\n'+license+'\n-->\n');
  console.log(out,fs.statSync(out).size,'bytes');
}
