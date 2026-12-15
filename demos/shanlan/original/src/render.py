import argparse,sys,subprocess,time
from pathlib import Path
import moderngl as gl
from PIL import Image
import art
from scene import *
SRC=Path(__file__).resolve().parent
def shader(name):
    return (SRC/name).read_text(encoding='utf-8')
def program(ctx,vs,fs):
    pre="#version 430 core\n"+shader('camera.glsl')+'\n'
    return ctx.program(vertex_shader=pre+shader(vs),fragment_shader=pre+shader(fs))
def bind(prog,**kwargs):
    for k,v in kwargs.items():
        if k in prog:
            prog[k].value=tuple(float(e) for e in v) if isinstance(v,np.ndarray) else (float(v) if isinstance(v,np.floating) else v)
def clamptex(tx):
    tx.repeat_x=tx.repeat_y=False
    return tx
class Cinema:
    def __init__(self,size,aa=1,samples=0,text=True):
        ctx=self.ctx=gl.create_standalone_context(require=430)
        print(ctx.info['GL_RENDERER'],size,aa,samples,flush=True)
        self.size=size
        self.drawtext=text
        self.raster=tuple(int(s*aa) for s in size)
        self.g=program(ctx,'object.vert','light.glsl')
        self.air=program(ctx,'quad.vert','air.glsl')
        self.final=program(ctx,'quad.vert','finish.glsl')
        self.passes=[ctx.vertex_array(prog,[]) for prog in (self.air,self.final)]
        self.shapes=[]
        for verts,idx,material in world():
            draw=ctx.vertex_array(self.g,[(ctx.buffer(verts.tobytes()),'3f 3f','vertex','normal')],index_buffer=ctx.buffer(idx.tobytes()))
            self.shapes.append((draw,material))
        self.fbos=[]
        def layer(size,depth=False,dtype='f2'):
            tex=clamptex(ctx.texture(size,4,dtype=dtype))
            fb=ctx.framebuffer([tex],ctx.depth_renderbuffer(size) if depth else None)
            self.fbos.append(fb)
            return tex,fb
        self.mirror,self.mirrorFB=layer((max(512,size[0]//2),max(288,size[1]//2)),True)
        self.raw,self.rawFB=layer(self.raster,True)
        self.msaa=ctx.simple_framebuffer(self.raster,4,samples=samples,dtype='f2') if samples>1 else self.rawFB
        self.graded,self.gradedFB=layer(self.raster)
        self.output,self.outFB=layer(size,dtype='f1')
        self.temp=ctx.texture((1,1),4,bytes(4))
        self.tex={}
        def asset(unit,shape,n,data,tile=False):
            tex=ctx.texture(shape,n,data)
            if not tile:clamptex(tex)
            tex.build_mipmaps()
            tex.filter=(gl.LINEAR_MIPMAP_LINEAR,gl.LINEAR)
            self.tex[unit]=tex
        asset(1,(3072,3072),2,art.canopy(),True)
        asset(2,(2048,1024),1,art.logo())
        asset(3,(2048,2048),2,art.porcelain(),True)
        if text:
            for s in (0,4,5):
                asset(8+s,(3840,2160),4,art.typeplate(s))
        grid=np.random.default_rng(217).integers(0,256,(128,128,128,3),dtype='u1')
        self.noise=ctx.texture3d((128,128,128),3,grid.tobytes())
        self.noise.filter=(gl.LINEAR,gl.LINEAR)
        bind(self.g,foliage=1,stamp=2,minerals=3,reflected=4,noise3=0)
        bind(self.air,scene=5,noise3=0)
        bind(self.final,film=6,title=7)
    def render(self,t,shot=None):
        ctx=self.ctx
        info=camera(t,shot)
        shot=info["shot"]
        for prog in (self.g,self.air,self.final):
            bind(prog,**info,screen=self.raster)
        self.noise.use(0)
        for slot in (1,2,3):
            self.tex[slot].use(slot)
        ctx.enable(gl.DEPTH_TEST)
        if shot==4:
            self.temp.use(4)
            self.mirrorFB.use()
            self.mirrorFB.clear(.008,.009,.01,40.)
            bind(self.g,mirror=-1.)
            for shape,m in self.shapes:
                if m not in (0,6):
                    bind(self.g,matID=m)
                    shape.render()
            self.mirror.build_mipmaps()
        self.mirror.use(4)
        self.msaa.use()
        self.msaa.clear(.083,.09,.094,40.)
        bind(self.g,mirror=1.)
        for shape,m in self.shapes:
            bind(self.g,matID=m)
            shape.render()
        if self.msaa!=self.rawFB:
            ctx.copy_framebuffer(self.rawFB,self.msaa)
        ctx.disable(gl.DEPTH_TEST)
        self.raw.build_mipmaps()
        self.gradedFB.use()
        self.raw.use(5)
        self.passes[0].render(vertices=3)
        self.outFB.use()
        self.graded.use(6)
        self.graded.build_mipmaps()
        self.tex.get(8+shot,self.temp).use(7)
        title=0.
        if self.drawtext:
            if shot==0:title=smooth((t-.55)/1.27)*(1-smooth((t-3.53)/1.02))
            if shot==4:title=smooth((t-19.04)/1.02)*(1-smooth((t-22.37)/1.06))
            if shot==5:title=smooth((t-23.95)/1.48)
        bind(self.final,titles=float(title),frameNumber=float(t*FPS))
        self.passes[1].render(vertices=3)
        pixels=self.outFB.read(components=3,alignment=1)
        return pixels
def encoder(name,w,h,fps,sound=None,mode='master'):
    cmd=['ffmpeg','-hide_banner','-loglevel','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{w}x{h}','-r',str(fps),'-i','pipe:0']
    if sound:cmd+=['-i',str(sound),'-c:a','aac','-b:a','320k','-ar','48000']
    if mode=='master':
        cmd+=['-c:v','libx264','-crf','15','-maxrate','48M','-bufsize','60M','-preset','fast','-threads','10']
    elif mode=='nv':
        cmd+=['-c:v','h264_nvenc','-preset','p6','-tune','hq','-rc','vbr','-cq','16','-b:v','37M','-maxrate','47M','-bufsize','52M','-spatial_aq','1','-multipass','fullres','-profile:v','high']
    else:
        cmd+=['-c:v','libx264','-crf','17','-preset','veryfast']
    cmd+=['-vf','scale=in_range=full:out_range=tv:out_color_matrix=bt709:flags=lanczos,format=yuv420p','-color_primaries','bt709','-colorspace','bt709','-color_trc','bt709','-movflags','+faststart','-metadata','title=山岚 · SHANLAN','-g',str(fps*2),str(name)]
    return subprocess.Popen(cmd,stdin=subprocess.PIPE)
def main():
    p=argparse.ArgumentParser()
    p.add_argument('--size',type=int,default=960)
    p.add_argument('--aa',type=float,default=1.)
    p.add_argument('--ms',type=int,default=0)
    p.add_argument('--clean',action='store_true')
    p.add_argument('--frames',nargs='+',type=float)
    p.add_argument('--movie')
    p.add_argument('--audio',default=None)
    p.add_argument('--prefix',default='test')
    p.add_argument('--fps',default=FPS,type=int)
    p.add_argument('--start',default=0.,type=float)
    p.add_argument('--end',default=DURATION,type=float)
    p.add_argument('--mode',default='master')
    args=p.parse_args()
    w=args.size; h=round(w*9/16)
    cam=Cinema((w,h),args.aa,args.ms,not args.clean)
    start=time.time()
    if args.movie:
        target=ROOT/args.movie
        target.parent.mkdir(parents=True,exist_ok=True)
        proc=encoder(target,w,h,args.fps,args.audio,args.mode)
        a=round(args.start*args.fps);b=round(args.end*args.fps)
        for i in range(a,b):
            frame=cam.render(i/args.fps)
            proc.stdin.write(frame)
            if i%30==0:
                print(f'{i-a+1}/{b-a} frames, {(i-a+1)/(time.time()-start):.2f} fps | {time.time()-start:.2f}s',flush=True)
        proc.stdin.close()
        rc=proc.wait()
        if rc:raise SystemExit(rc)
        print(target, target.stat().st_size,flush=True)
    else:
        times=args.frames or [2.75,7.,12.,16.72,21.2,28.5]
        for t in times:
            frame=cam.render(t)
            im=Image.frombytes("RGB",(w,h),frame)
            name=ROOT/'review'/f'{args.prefix}-{t:05.2f}.png'
            im.save(name)
            print(t,name.name,cam.ctx.error,flush=True)
    print('Finished in',time.time()-start,flush=True)
if __name__=='__main__':main()
