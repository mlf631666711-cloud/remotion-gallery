import sys,subprocess,time,os
import numpy as np
import moderngl as gl
from PIL import Image
from timeline import Film
from film import source,step,mix
class Output(Film):
    def setup(self,n):
        self.n=n
        c=self.c
        self.summed=c.texture((self.w,self.h),4,dtype='f2')
        self.summed.repeat_x=False;self.summed.repeat_y=False
        self.multi=c.framebuffer(self.summed)
        self.single=c.framebuffer(c.texture((self.w,self.h),4))
        self.prog=c.program(vertex_shader=source('plane.vert'),fragment_shader=source('common.glsl')+"""
uniform sampler2D samp;
uniform float fac;
void main(){frag=texture(samp,uv)*fac;}
""")
        self.blend=c.vertex_array(self.prog,[])
        self.final=c.program(vertex_shader=source('plane.vert'),fragment_shader=source('common.glsl')+source("resolve.frag"))
        self.fvao=c.vertex_array(self.final,[])
        for p in (self.prog,self.final):
            p['center'].value=(0.,0.);p['size'].value=(3.55555555,2.);p['angle'].value=0.
        self.prog['samp'].value=2
        self.final['frame'].value=3
        self.final['depth'].value=4
        self.seq={1:[0],2:[1,0],4:[1,3,0,2],6:[2,5,1,4,0,3],8:[3,6,1,4,7,2,5,0],12:[2,7,10,5,0,8,3,11,6,1,9,4]}
    def render(self,t,still=False):
        c=self.c
        # subframe exposure integral with a stratified 2D sample pattern
        self.multi.use()
        self.multi.clear()
        speed=max([step(a-.21,a,t)*step(b+.21,b,t) for a,b in [(1.08,1.86),(2.59,3.19),(5.41,6.08),(7.08,7.85),(9.06,9.65),(9.81,10.34),(13.26,13.91),(17.8,18.7),(18.89,19.55),(21.34,22.11),(22.81,25.12),(25.61,26.36),(28.1,28.70)]])
        n=self.n
        if speed>.04 and self.n==6:n=8
        if speed>.04 and self.n==8:n=12
        exp=0 if still else mix(.314,.458,speed)
        self.prog['fac'].value=1./n
        order=self.seq[n]
        for j in range(n):
            k=(j+1 if j%2==0 else j-1) if n>1 else 0
            dt=(k+.5)/n-.5
            dx=((order[j]+.5)/n-.5)*2/self.h
            dy=((j+.5)/n-.5)*2/self.h
            self.frame(t+exp*dt/60.,dx,dy)
            self.multi.use()
            self.buf.use(2)
            c.enable(gl.BLEND)
            c.blend_func=(gl.ONE,gl.ONE)
            self.blend.render(mode=gl.TRIANGLE_STRIP,vertices=4)
            c.disable(gl.BLEND)
            c.blend_func=(gl.SRC_ALPHA,gl.ONE_MINUS_SRC_ALPHA)
        self.single.use()
        self.summed.build_mipmaps(0,5)
        self.summed.use(3)
        self.depth.use(4)
        strength=step(1.61,1.971,t)*step(3.15,2.45,t)*4.1+step(5.49,6.26,t)*step(9.52,8.63,t)*5.7+step(17.64,18.61,t)*step(22.18,21.28,t)*5.72
        focus=step(1.,1.93,t)*step(3.16,2.49,t)*.29+step(19.,19.85,t)*.192
        self.final['t'].value=t;self.final['aperture'].value=strength*self.h/1080;self.final['focus'].value=focus
        self.fvao.render(mode=gl.TRIANGLE_STRIP,vertices=4)
        return self.single.read(components=3,alignment=1)
    def still(self,t,file):
        Image.frombytes("RGB",(self.w,self.h),self.render(t,True)).save(file,quality=96)
    def movie(self,start,end,name):
        w,h=self.w,self.h
        args=['ffmpeg','-nostdin','-hide_banner','-loglevel','error','-y','-f','rawvideo','-vcodec','rawvideo','-s',f'{w}x{h}','-pix_fmt','rgb24','-r','60','-i','-','-ss',str(start/60),'-i','TIKO - Pocket Beat.wav','-map','0:v:0','-map','1:a:0','-vf','scale=in_range=full:out_range=limited:out_color_matrix=bt709,format=yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-c:v','libx264','-threads','14','-preset','veryfast','-crf','14','-g','120','-af','volume=0dB','-c:a','aac','-b:a','320k','-movflags','+faststart','-t',str((end-start)/60),name]
        p=subprocess.Popen(args,stdin=subprocess.PIPE)
        now=time.perf_counter()
        try:
            for j in range(start,end):
                data=self.render(j/60)
                p.stdin.write(data)
                if (j-start)%60==59:
                    e=time.perf_counter()-now
                    print(j+1,'frames',round(e,2),'sec',round((j-start+1)/e,2),'fps',flush=True)
        finally:p.stdin.close()
        assert p.wait()==0
if __name__=='__main__':
    f=Output(int(sys.argv[2]));f.setup(int(sys.argv[3]))
    if sys.argv[1]=='movie':f.movie(int(sys.argv[4]),int(sys.argv[5]),sys.argv[6])
    if sys.argv[1]=='still':
        for s in sys.argv[4:]:f.still(float(s),'look'+s+'.jpg')
    if sys.argv[1]=='bench':
        now=time.perf_counter()
        for s in (0,1.86,3.1,4.,6.7,8.32,10.6,13.5,16.8,18.5,20.8,22.2,23.9,25.5,27.,29.5):
            x=time.perf_counter()
            for j in range(6):f.render(s+j/60)
            print(s,round((time.perf_counter()-x)*10,2),'sec per sec',flush=True)
        print('seconds for 30s:',(time.perf_counter()-now)*18.75)
