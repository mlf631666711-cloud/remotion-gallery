from pathlib import Path
import os,sys,time,math
from math import sin,cos,pi,radians,exp,sqrt
import numpy as np
from PIL import Image,ImageDraw
import moderngl as gl
import design,model
os.chdir(Path(__file__).resolve().parent)
def step(a,b,x):
    y=min(1.,max((x-a)/(b-a),0.))
    return y*y*(3.-2.*y)
def curve(a,b,x):
    y=min(1.,max((x-a)/(b-a),0.))
    return y**3*(10+y*(6*y-15))
def mix(a,b,k):
    return a+(b-a)*k
def rotmatrix(x,y,z):
    a,b,c=map(radians,[x,y,z])
    sx,cx,sy,cy,sz,cz=sin(a),cos(a),sin(b),cos(b),sin(c),cos(c)
    return np.array([[cz,-sz,0],[sz,cz,0],[0,0,1]])@np.array([[cy,0,sy],[0,1,0],[-sy,0,cy]])@np.array([[1,0,0],[0,cx,-sx],[0,sx,cx]])
def uniform(p,**kw):
    for k,v in kw.items():
        if isinstance(v,np.ndarray):p[k].write(v.astype('f4').tobytes())
        else:p[k].value=v
def source(file):
    return Path(file).read_text(encoding='utf-8-sig')
class Render:
    def __init__(self,h=720):
        self.w=w=round(h*16/9)
        self.h=h
        self.c=c=gl.create_standalone_context(require=430)
        self.buf=c.texture((w,h),4,dtype='f1')
        self.depth=c.depth_texture((w,h));self.depth.compare_func=''
        self.fbo=c.framebuffer(self.buf,self.depth)
        self.fbo.use()
        self.device=c.program(vertex_shader=source("device.vert"),fragment_shader=source("device.frag"))
        geo,ind=model.make()
        self.devicevao=c.vertex_array(self.device,[(c.buffer(geo),'3f 3f 2f 1f 1f','position','normal','u','mat','part')],c.buffer(ind))
        self.decal=self.tex(design.decals())
        self.delta=(0,0)
        self.extras()
    def tex(self,im):
        tx=self.c.texture(im.size,len(im.getbands()),im.tobytes())
        tx.build_mipmaps();tx.anisotropy=8.
        tx.repeat_x=False;tx.repeat_y=False
        return tx
    def draw(self,t,z=.345,rot=(-16,18,10),center=(0,0),pivot=(0,0,.0),dist=16.,angle=.8,variant=0):
        self.c.enable(gl.DEPTH_TEST|gl.CULL_FACE)
        self.decal.use(0)
        push,hit,pulse=activity(t)
        blink=sum(step(b-.084,b,t)*step(b+.14,b+.05,t) for b in [3.71,5.18,26.92,28.4])
        uniform(self.device,rot=rotmatrix(*rot).T,pivot=pivot,center=(center[0]+self.delta[0],center[1]+self.delta[1]),zoom=z,angle=angle,dist=dist,push=push,hit=hit,t=t,spinLight=t*1.6,silk=0,pulse=pulse,variant=variant,blink=blink)
        self.devicevao.render()
        self.c.disable(gl.CULL_FACE|gl.DEPTH_TEST)
    def read(self):
        return Image.frombytes('RGB',(self.w,self.h),self.fbo.read(components=3)).transpose(Image.Transpose.FLIP_TOP_BOTTOM)
    def extras(self):pass
def activity(t):
    from score import activity as events;return events(t)
if __name__=="__main__":
    r=Render(846)
    for i,cam in enumerate([(.33,(-17,16,12)),(.35,(0,0,0)),(.84,(-36,-18,-12),(0,0),(1.9,.986,.5)),(.815,(-53,19,14),(0,0),(-.29,-1.08,.48))]):
        r.fbo.clear(.924,.91,.88)
        r.draw(4.4,*cam)
        r.read().save(f"dev{i}.png")


