"""PRISM-01 motion renderer. Run from its project folder. All assets are generated locally."""
import os,time,math,sys,subprocess,argparse
from pathlib import Path
import numpy as np
import moderngl as gl
from PIL import Image
from sequence import *
base=Path(__file__).resolve().parent
root=base.parent; data=root/'work'
def shader(name,defines=''):
    return (base/name).read_text(encoding='utf-8-sig').replace('#include studio','#define '+defines+'\n'+(base/'studio.glsl').read_text(encoding='utf-8-sig'))
def setp(pr,**kwargs):
    for k,v in kwargs.items():
        if k not in pr:continue
        if isinstance(v,np.ndarray):
            pr[k].write(v.astype('f4').tobytes())
        else:pr[k].value=v
def pulse_at(t):
    beats=(.31,.54,1.33,1.58,2.22,2.81,3.33,3.58,4.23,4.84,5.67,6.15,6.49,7.17,7.65,8.38,8.87,9.01,9.17,9.31,9.46,9.61,9.73,10.16,10.43,10.76,11.16,11.45,11.66,12.03,12.42,12.83,13.45,14.36)
    return max(hit(t,b,.082) for b in beats)
specfile=data/'spectrum.npy'
frequency=np.load(specfile) if specfile.exists() else None
def levels(t):
    a=np.arange(38)
    u=np.sin(.231*a-t*5.)**2
    env=(.46+.19*np.cos(a*.73+t*4.4)+.11*np.cos(a*.29-t*5.12)+.16*np.sin(a*1.3+t*6)+.1*np.sin(2.1*a-t*8.52))
    env*=.46+.89*abs(np.sin(a*.226+t*3.1))
    if frequency is not None:
        frame=min(int(t*120),len(frequency)-2);k=t*120-frame
        measured=(1-k)*frequency[frame]+k*frequency[frame+1]
        env=.54*env+.58*measured**1.38
        env*=.83+.22*np.cos(.50*a+5.91*t)
    return (.36+np.clip(env,0.,1.)*(4.37+1.18*pulse_at(t)+.42*np.cos(t*15))).astype('f4')
class Renderer:
    def __init__(self,w,h):
        self.w=w;self.h=h;self.sz=w,h
        self.ctx=ctx=gl.create_standalone_context(require=430)
        print(ctx.info['GL_RENDERER'], self.sz,flush=True)
        self.mesh=[]
        scene=np.load(data/'scene.npz')
        self.pr={}
        for k in ('SURFACE','GLASS','AO','LENS','GRADE','OUT'):
            kind='product' if k in ('SURFACE','GLASS') else 'screen'
            self.pr[k]=ctx.program(vertex_shader=shader('product.vert' if kind=='product' else 'full.vert'),fragment_shader=shader(kind+'.frag',k))
        self.pr['SHADOW']=ctx.program(vertex_shader=shader('product.vert'),fragment_shader='#version 430\nvoid main(){}')
        self.lightmap=ctx.depth_texture((2048,2048))
        self.lightmap.compare_func='<='
        self.lightmap.repeat_x=self.lightmap.repeat_y=False
        self.lampfb=ctx.framebuffer([],self.lightmap)
        self.flat={k:ctx.vertex_array(self.pr[k],[]) for k in ('AO','LENS','GRADE','OUT')}
        for j in range(3):
            name='SURFACE' if j==0 else 'GLASS'
            pr=self.pr[name]
            vb=ctx.buffer(scene['arr_'+str(1+j*2)].tobytes())
            ib=ctx.buffer(scene['arr_'+str(2+j*2)].tobytes())
            inputs=(('pos','3f'),('normal','3f'),('id','1f'),('grp','1f'),('tc','2f'))
            fmt=' '.join(b if a in pr else str(int(b[0])*4)+'x' for a,b in inputs)
            att=[a for a,b in inputs if a in pr]
            self.mesh.append(ctx.vertex_array(pr,[(vb,fmt,*att)],ib))
            if j==0:
                prd=self.pr['SHADOW']
                fmt=' '.join(b if a in prd else str(int(b[0])*4)+'x' for a,b in inputs)
                att=[a for a,b in inputs if a in prd]
                self.shadows=ctx.vertex_array(prd,[(vb,fmt,*att)],ib)
            mt=np.zeros((40,6),'f4')
            mt[:len(scene['arr_0'])]=scene['arr_0']
            setp(pr,color=mt[:,:3],params=mt[:,3:],decals=1,under=2)
        self.images=[]
        for i,(p,ch) in enumerate([('decals.png','L'),('type.png','RGBA')]):
            im=Image.open(data/p).convert(ch)
            tx=ctx.texture(im.size,len(ch),im.tobytes());tx.build_mipmaps()
            tx.repeat_x=tx.repeat_y=False;tx.anisotropy=8
            self.images.append(tx)
        self.depth=ctx.depth_renderbuffer(self.sz)
        def fb(d=False,dtype='f2'):
            tx=ctx.texture(self.sz,4,dtype=dtype);tx.repeat_x=tx.repeat_y=False
            return ctx.framebuffer([tx],self.depth if d else None)
        self.f0=fb(True)
        self.f1=fb(True)
        self.f2=fb()
        self.via=fb()
        self.acc=fb()
        self.output=fb(False,'f1')
        self.via.clear()
    def draw(self,t,internal,jitter,it):
        view,eye,foc,dof,rot,w=camera(t,internal)
        view[0]+=view[3]*jitter[0]*2/self.w
        view[1]+=view[3]*jitter[1]*2/self.h
        power=(.094+.91*ease(t,.08,1.52))*(1.-.16*hit(t,5.56,.23))
        pu=pulse_at(t)
        d=layout(t,internal)
        opening=ease(t,.215,1.63)
        turn=rad(dial_angle(t))
        # moving strip and softbox intensity, independent of camera orbit
        slit=float(np.interp(t,[0,.63,1.72,2.38,3.91,4.68,5.63,6.55,7.57,8.88,9.72,10.6,11.64,12.51,13.76,15.47,16],
                                [-1.22,-.36,.89,1.56,-1.53,-.63,.9,-.62,-1.43,.89,.23,-1.26,-.5,.71,1.52,-1.21,-1.62]))
        red=.13+.62*hit(t,.52,.46)+.53*hit(t,4.4,.39)+.78*hit(t,6.28,.67)+.45*hit(t,8.07,1.34)+.68*hit(t,9.7,.33)+.27*hit(t,12.49,.67)+.074*pu
        common=dict(VP=view.T,eye=eye,cam=rot,size=self.sz,time=t,pulse=pu,red=red,opening=opening,sweep=slit,
                    power=power,spin=turn,dial=turn,separation=float(d[6]/50.),dz=d,spectrum=levels(t),detail=1.,
                    frame=float(it),zoom=foc/w,aperture=dof,focus=foc,scale=float(w/foc/self.w),lock=ease(t,13.18,14.18))
        ctx=self.ctx
        # contact shadows, area approximation by sampling across the physical softbox
        lamp=np.eye(4)
        lamp[:3,:3]=np.diag([1/78,1/78,-1/104])@globals()['rot'](-26+jitter[1]*10,-34+jitter[0]*13,0).T
        self.lampfb.use()
        self.lampfb.clear()
        ctx.enable_only(gl.DEPTH_TEST|gl.CULL_FACE)
        setp(self.pr['SHADOW'],VP=lamp.T,spin=turn,time=t,dz=d)
        self.shadows.render()
        self.lightmap.use(5)
        common.update(lamp=lamp.T,shadowDepth=5)
        # Forward opaque + paired horizon occlusion
        self.f0.use();self.f0.clear()
        ctx.enable_only(gl.DEPTH_TEST|gl.CULL_FACE)
        ctx.depth_func='<'
        self.images[0].use(1)
        setp(self.pr['SURFACE'],**common)
        self.mesh[0].render()
        ctx.enable_only(0)
        self.f1.use()
        self.f0.color_attachments[0].use(0)
        self.via.color_attachments[0].use(3)
        setp(self.pr['AO'],src=0,via=3,**common)
        self.flat['AO'].render(vertices=3)
        setp(self.pr['GLASS'],**common)
        for j in (1,2):
            ctx.copy_framebuffer(self.f2,self.f1)
            self.f1.use()
            self.f2.color_attachments[0].use(2)
            ctx.enable_only(gl.DEPTH_TEST|gl.CULL_FACE)
            self.mesh[j].render()
        # Thin lens, in-focus gate and highlight bloom in HDR
        ctx.enable_only(0)
        self.f2.use()
        self.f1.color_attachments[0].use(0)
        setp(self.pr['LENS'],src=0,**common)
        self.flat['LENS'].render(vertices=3)
    def render(self,t,samples=2):
        ctx=self.ctx
        self.acc.clear()
        for s in range(samples):
            j=(s+.5)/samples-.5
            offs=(j,((s*max(1,int(samples*.618033)))%samples+.5)/samples-.5)
            if samples==2:offs=(j,-j)
            elif samples>=5:
                offsets=[(-.375,-.125),(.125,.375),(-.125,-.375),(.375,.125),(-.25,.25),(.25,-.25)]
                if samples==6:offs=offsets[s]
                else:offs=((s*.754877666+.27)%1-.5,(s*.569840291+.3)%1-.5)
            if samples==4:offs=[(-.125,-.375),(.375,-.125),(-.375,.125),(.125,.375)][s]
            # shutter narrows during through-portal move
            a=max(0.,t+j*.414/FPS)
            if 5.225<a<5.71:
                self.draw(a,True,offs,s)
                ctx.copy_framebuffer(self.via,self.f2)
            self.draw(a,a>=5.71,offs,s)
            self.acc.use()
            tx=self.f2.color_attachments[0];tx.build_mipmaps(max_level=8);tx.use(0)
            setp(self.pr['GRADE'],size=self.sz,src=0,sh=1./samples,intensity=.94)
            ctx.enable_only(gl.BLEND);ctx.blend_func=(gl.ONE,gl.ONE)
            self.flat['GRADE'].render(vertices=3)
        ctx.enable_only(0)
        self.output.use()
        self.acc.color_attachments[0].use(0)
        self.images[1].use(1)
        setp(self.pr['OUT'],src=0,title=1,size=self.sz,frame=t*FPS,noise=.0087,lock=ease(t,13.18,14.18))
        self.flat['OUT'].render(vertices=3)
    def frame(self,t,ss):
        self.render(t,ss)
        return self.output.read(components=4,alignment=1)
def main():
    p=argparse.ArgumentParser()
    p.add_argument('--width','-w',type=int,default=960);p.add_argument('--ss','-s',type=int,default=2)
    p.add_argument('--test','-t',nargs='+',type=float);p.add_argument('--start',type=float,default=0);p.add_argument('--end',type=float,default=DURATION)
    p.add_argument('--fps',type=int,default=FPS);p.add_argument('--out',default='work/picture.mp4');p.add_argument('--scale',type=int,default=0)
    args=p.parse_args()
    W=args.width;H=round(W*9/16);r=Renderer(W,H)
    tic=time.perf_counter()
    if args.test:
        for t in args.test:
            image=Image.frombytes('RGBA',(W,H),r.frame(t,args.ss)).transpose(Image.Transpose.FLIP_TOP_BOTTOM)
            image.convert('RGB').save(root/'proof'/('%06.3f.png'%t),compress_level=1)
            print(f'{t:.3f} at {time.perf_counter()-tic:.2f}s',flush=True)
        print('GL',r.ctx.error)
        return
    filt='vflip,'
    if args.scale:filt+='scale='+str(args.scale)+':-2:flags=lanczos,'
    filt+='scale=out_color_matrix=bt709:out_range=tv,format=yuv420p'
    proc=subprocess.Popen(['ffmpeg','-loglevel','error','-y','-f','rawvideo','-pix_fmt','rgba','-s',f'{W}x{H}','-r',str(args.fps),'-i','-',
        '-vf',filt,'-an','-c:v','h264_nvenc','-preset','p6','-rc','vbr','-cq','15','-b:v','0','-g',str(args.fps*2),
        '-profile:v','high','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-movflags','+faststart',str(root/args.out)],stdin=subprocess.PIPE)
    n=round((args.end-args.start)*args.fps)
    for i in range(n):
        t=args.start+i/args.fps
        ss=args.ss
        if ss>4 and any(l<=t<=h for l,h in [(1.87,2.34),(3.92,4.34),(5.295,5.605),(6.57,7.12),(8.97,9.68),(9.9,10.32),(11.62,12.11),(13.01,13.49)]):
            ss=ss+6
        proc.stdin.write(r.frame(t,ss))
        if i%24==0 or i==n-1:
            dt=time.perf_counter()-tic
            print(f'{i+1}/{n}  {dt:.2f}s  {(i+1)/dt:.2f} fps   remaining {dt*(n/(i+1)-1):.1f}s  {r.ctx.error}',flush=True)
    proc.stdin.close()
    if proc.wait()!=0:raise RuntimeError('ffmpeg failed')
if __name__=='__main__':main()

