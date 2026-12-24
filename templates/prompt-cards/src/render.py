"""Render the exact web carousel with temporal supersampling and a fixed frame clock."""
from project import *
import moderngl as gl
from PIL import Image
import numpy as np,cv2,time
from concurrent.futures import ThreadPoolExecutor
import argparse
ap=argparse.ArgumentParser()
ap.add_argument('--fps',type=int,default=60)
ap.add_argument('--width',type=int,default=1920)
ap.add_argument('--test',action='store_true')
ap.add_argument('--x264',action='store_true',help='Encode H.264 directly with libx264 instead of NVENC')
ap.add_argument('--portrait',action='store_true')
ap.add_argument('--len',type=float,default=52)
ap.add_argument('--name',default='out/silent.mp4')
ap.add_argument('--samples',type=int,default=6)
ap.add_argument('--start',type=float,default=0)
args=ap.parse_args()
VW,VH=(900,1600) if args.portrait else (1920,1080)
variant="V" if args.portrait else ""
size=(args.width,round(args.width*VH/VW))
fps=args.fps
start=time.monotonic()
ctx=gl.create_standalone_context(require=330)
print(ctx.info['GL_RENDERER'],size,flush=True)
def tex(name):
 im=Image.open(name)
 if im.mode not in ['RGB','RGBA']:raise ValueError('Use RGB or RGBA textures')
 t=ctx.texture(im.size,len(im.getbands()),im.tobytes(),alignment=1)
 t.repeat_x=t.repeat_y=False
 t.build_mipmaps()
 t.filter=(gl.LINEAR_MIPMAP_LINEAR,gl.LINEAR)
 return t
def targets():
 return ctx.framebuffer(color_attachments=[ctx.texture(size,4)])
frame=targets()
total=[targets(),targets()]
base='#version 330\n#define SIGN_Y 1.\n'
program=ctx.program(vertex_shader=base+Path('quad.vert').read_text('utf8'),fragment_shader=base+Path('layer.frag').read_text('utf8'))
quad=ctx.buffer(np.asarray([[-1,-1],[1,-1],[-1,1],[1,1]],'f4').tobytes())
draw=ctx.vertex_array(program,[(quad,'2f','vertex')])
program['screen'].value=(VW,VH)
program['tex'].value=0;program['movie'].value=1
mixp=ctx.program(vertex_shader=base+'''in vec2 vertex;
void main(){gl_Position=vec4(vertex,0.,1.);}''',fragment_shader=base+'''uniform sampler2D previous, current;
uniform float gain; out vec4 result;
void main(){ivec2 xy=ivec2(gl_FragCoord.xy);result=mix(texelFetch(previous,xy,0),texelFetch(current,xy,0),gain);}''')
mixdraw=ctx.vertex_array(mixp,[(quad,'2f','vertex')])
mixp['previous'].value=0;mixp['current'].value=1
covers=[tex(f'art/cover{i:02}.png') for i in order]
pulls=[tex(f'art/pull{variant}{i:02}.png') for i in order]
huds=[tex(f'art/hud{variant}{i:02}.png') for i in order]
signature=tex('art/signature.png')
class Clip:
 def __init__(self):
  self.f=-1;self.i=-1;self.cap=None
  self.t=ctx.texture((832,468),3)
  self.t.swizzle='BGR1';self.t.repeat_x=self.t.repeat_y=False
  self.t.filter=(gl.LINEAR,gl.LINEAR)
 def at(self,i,t):
  if self.i!=i:
   if self.cap:self.cap.release()
   self.cap=cv2.VideoCapture(f'snips/{order[i]}.mp4')
   self.i=i;self.f=-1
  f=min(int(self.cap.get(cv2.CAP_PROP_FRAME_COUNT))-1,int(t*self.cap.get(cv2.CAP_PROP_FPS)+.0001))
  if f!=self.f:
   if self.f>f or f-self.f>8:self.cap.set(cv2.CAP_PROP_POS_FRAMES,f);self.f=f-1
   while self.f<f:
    if not self.cap.grab():raise ValueError([i,f,self.f])
    self.f+=1
   ok,pixels=self.cap.retrieve()
   if not ok:raise ValueError([i,f])
   self.t.write(pixels)
  self.t.use(1)
clips=Clip()
def special(kind,i,progress,alpha=1.):
 program['kind'].value=kind
 program['bounds'].value=(VW/2,VH/2,VW,VH)
 program['pad'].value=0.
 program['angle'].value=0.
 program['info'].value=(alpha,0.,float(i),progress)
 huds[i].use(0)
 draw.render(gl.TRIANGLE_STRIP)
def render(state):
 frame.use()
 ctx.enable(gl.BLEND)
 ctx.blend_func=gl.SRC_ALPHA,gl.ONE_MINUS_SRC_ALPHA
 idx=state['badge']
 special(0,idx,0.)
 for x in state['layers']:
  kind=x['kind'];i=x['i']
  program['kind'].value=kind
  program['bounds'].value=(x['x'],x['y'],x['w'],x['h'])
  program['angle'].value=x['a']
  program['pad'].value=88.
  program['fx'].value=(x['light'],x['blur'],x['opacity'],x['shine'])
  program['info'].value=(x.get('tier',x['mask']),x.get('glint',x['open']),float(i),x.get('reveal',x.get('fold',0.)))
  if kind==2:
   clips.at(i,state['clip'])
   pulls[i].use(0)
  elif kind==4:signature.use(0)
  else:covers[i].use(0)
  draw.render(gl.TRIANGLE_STRIP)
 if state['hud']>0:special(3,idx,state['progress'],state['hud'])
 ctx.disable(gl.BLEND)
def many(nodes):
 last=frame
 for j,state in enumerate(nodes):
  render(state)
  if len(nodes)>1:
   output=total[j%2]
   output.use()
   last.color_attachments[0].use(0);frame.color_attachments[0].use(1)
   mixp['gain'].value=1./(j+1)
   mixdraw.render(gl.TRIANGLE_STRIP)
   last=output
 return last.read(components=3,alignment=1)
def states(times,samples=1):
 code="""require('./motion.js');
 const v=JSON.parse(require('fs').readFileSync(0,'utf8'));
 for(let t of v.times){
  const phase=Paper.phase(t);
  const fast=t<50.7&&(phase.u<(phase.big?1.33:.88)||(phase.u>1.19&&phase.u<2.09)||phase.u>5.22);
  const samples=fast?(phase.big&&phase.u<.98?Math.min(52,3*v.samples):v.samples):1;
  const states=Array.from({length:samples},(_,k)=>Paper.scene(t+((k+.5)/samples-.5)*.50/v.fps,null,v.portrait));
  console.log(JSON.stringify(states));
 }"""
 out=sp.check_output(['node','-e',code],input=json.dumps(dict(times=times,samples=samples,fps=fps,portrait=args.portrait)).encode())
 for s in out.splitlines():yield json.loads(s)
if args.test:
 times=[0,.32,.61,.87,1.23,1.58,1.86,2.85,5.48,6.25,6.94,8.76,14.7,20.7,26.7,32.7,38.7,44.7,47.75,47.995,48.28,48.545,48.9,49.18,49.37,49.5,49.59,49.74,50.02,50.21,50.41,50.9,51.97]
 for i,(t,f) in enumerate(zip(times,states(times,4))):
  raw=many(f)
  Image.frombytes('RGB',size,raw).save(f'out/test{variant}{i:02}.jpg',quality=95,subsampling=0)
 print('stills',time.monotonic()-start,flush=True)
else:
 cmd=['ffmpeg','-loglevel','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s','%dx%d'%size,'-r',str(fps),'-i','-','-vf','scale=out_color_matrix=bt709:in_range=pc:out_range=tv,format=yuv420p','-colorspace','bt709','-color_trc','bt709','-color_primaries','bt709','-c:v','h264_nvenc','-preset','p6','-tune','hq','-rc','vbr','-cq','15','-b:v','0','-g',str(fps*2),'-movflags','+faststart',args.name]
 if args.x264:
  cmd[cmd.index('-c:v'):cmd.index('-g')]=['-c:v','libx264','-crf','17','-threads','9','-preset','fast','-profile:v','high']
 proc=sp.Popen(cmd,stdin=sp.PIPE)
 frames=round(fps*args.len)
 with ThreadPoolExecutor(1) as pool:
  task=None
  for a in range(0,frames,300):
   times=[args.start+k/fps for k in range(a,min(a+300,frames))]
   for j,nodes in enumerate(states(times,args.samples)):
    raw=many(nodes)
    if task:task.result()
    task=pool.submit(proc.stdin.write,raw)
    if (j+a)%120==0:print(j+a,frames,'elapsed',round(time.monotonic()-start,1),flush=True)
  task.result()
 proc.stdin.close()
 if proc.wait():raise ValueError('ffmpeg')
 print('rendered',time.monotonic()-start,flush=True)
