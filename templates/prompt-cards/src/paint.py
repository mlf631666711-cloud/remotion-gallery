from project import *
from playwright.sync_api import sync_playwright
with sync_playwright() as pw:
 browser=pw.chromium.launch(channel='chrome',headless=True)
 page=browser.new_page()
 design=Path('design.js').read_text('utf8')
 page.add_script_tag(content='window.paint='+design)
 page.add_script_tag(content='window.paintWeb='+design.replace("canvas.toDataURL('image/png')","canvas.toDataURL('image/webp',mode==='cover'?.93:.95)"))
 for i,row in enumerate(entries):
  obj='data:image/png;base64,'+base64.b64encode(Path(f'art/obj{i:02}.png').read_bytes()).decode()
  for mode in ['cover','pull','pullV','hud','hudV']:
   args=[row,i,obj,mode,1 if mode=='hud' else 2]
   data=page.evaluate('a=>window.paint(...a)',args)
   Path(f'art/{mode}{i:02}.png').write_bytes(base64.b64decode(data))
   if mode not in ('hud','hudV'):
    lite=page.evaluate('a=>window.paintWeb(...a)',args)
    Path(f'site/{mode}{i:02}.webp').write_bytes(base64.b64decode(lite))
 # Optical centering keeps the wordmark and the three shaped strips on the same baseline.
 signature=page.evaluate('''()=>{
   const a=document.createElement('canvas');a.width=2560;a.height=400;
   const c=a.getContext('2d');
   c.font='bold 304px Arial, sans-serif';c.letterSpacing='-14px';
   const name='Remotion Gallery',m=c.measureText(name);
   const height=m.actualBoundingBoxAscent+m.actualBoundingBoxDescent;
   const width=m.actualBoundingBoxLeft+m.actualBoundingBoxRight;
   const scale=Math.min(2490/width,353/height);
   c.translate(1280,200);c.scale(scale,scale);c.fillStyle='#faf8f3';
   c.fillText(name,(m.actualBoundingBoxLeft-m.actualBoundingBoxRight)*.5,
     (m.actualBoundingBoxAscent-m.actualBoundingBoxDescent)*.5);
   return a.toDataURL('image/png').split(',')[1];
 }''')
 Path('art/signature.png').write_bytes(base64.b64decode(signature))
 browser.close()
