import {build} from 'esbuild';
import fs from 'node:fs';
import path from 'node:path';
import {gzipSync} from 'node:zlib';
import {fileURLToPath} from 'node:url';
const here=path.dirname(fileURLToPath(import.meta.url));
const source=path.resolve(process.argv[2]||here);
process.chdir(source);
const read=f=>fs.readFileSync(f,'utf8').trim();
const cfg=JSON.parse(read('project.json'));
const data=(f,t)=>'data:'+t+';base64,'+fs.readFileSync(f).toString('base64');
const html=read('src/page.html').replace('/* STYLES */',()=>read('src/style.css'));
const prompts=read('PROMPTS.md').split(/^## .+$/gm).slice(1).map(s=>s.trim());
if(prompts.length!==2)throw Error('Expected human and breakdown prompts in PROMPTS.md');
const zip=gzipSync(fs.readFileSync('examples/'+cfg.id+'.glb'),{level:6}).toString('base64');
const assets={cover:data('assets/cover.webp','image/webp'),reel:data('assets/strip.webp','image/webp')};
const bundle=await build({absWorkingDir:source,entryPoints:['src/app.js'],bundle:true,minify:true,legalComments:'inline',format:'iife',nodePaths:[path.join(here,'node_modules')],target:'es2022',write:false,plugins:[{name:'assets',setup(b){
 b.onResolve({filter:/assets\.generated\.js$/},()=>({path:'inline',namespace:'data'}));
 b.onLoad({filter:/.*/,namespace:'data'},()=>({contents:'export const {data,cfg,prompts,model}=window.motionAssets;'}));
}}]});
const text=bundle.outputFiles[0].text.replace(/<\/script/gi,'<\\/script');
const license=read('THREE-LICENSE.txt');
for(const kind of ['site','demo','study']){
 const files={...assets,...(kind==='study'?{sound:data('assets/score.mp3','audio/mpeg')}:{film:kind==='site'?'./film.mp4':data('film.mp4','video/mp4')})};
 const meta=JSON.stringify({cfg,prompts,data:files,model:zip}).replaceAll('<','\\u003c');
 const js='window.motionAssets='+meta+';\n'+text+'\ndelete window.motionAssets;';
 const out=kind==='site'?'index.html':cfg.id+(kind==='demo'?'-Demo.html':'-Study.html');
 const siteNav = out === "index.html" ? '<script src="../../gallery/back.js" defer></script>' : "";
  fs.writeFileSync(out,html.replace('</head>',siteNav+'</head>').replace('/* BUNDLE */',()=>js)+'\n<!-- Three.js\n'+license+'\n-->\n');
 console.log(cfg.id,out,fs.statSync(out).size);
}
