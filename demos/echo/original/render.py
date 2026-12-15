"""ECHO. Procedural renderer. Run from this directory with python render.py movie."""
import moderngl as m, numpy as np, cv2, subprocess as sp, sys, time, os, math
from pathlib import Path
from functools import lru_cache
fps=60
beat=30/64
ctx=m.create_standalone_context(require=430)
print(ctx.info['GL_RENDERER'],flush=True)
quadV="""#version 430
void main(){gl_Position=vec4((gl_VertexID==1)?3.:-1.,(gl_VertexID==2)?3.:-1.,0.,1.);}"""
def load(p):return Path(p+'.glsl').read_text(encoding='utf-8-sig')
def program(vert,frag,index=-1):
    h='#version 430\n'+('#define kind '+str(index)+'\n' if index>=0 else '')+load('common')+'\n'
    return ctx.program(vertex_shader=h+load(vert) if vert else quadV,fragment_shader=h+load(frag))
bg,post,final=[program(None,name) for name in ('bg','post','finish')]
meshes=[program('mesh','light',k) for k in range(4)]
quad={p:ctx.vertex_array(p,[]) for p in (bg,post,final)}
@lru_cache(None)
def surface(k,nx,ny):
    a,b=np.meshgrid(np.linspace(0,1,nx+1),np.linspace(0,1,ny+1))
    coords=np.stack((a,b),axis=2).astype('f4')
    inds=np.arange((nx+1)*(ny+1),dtype='u4').reshape(ny+1,nx+1)[:-1,:-1].reshape(-1,1)
    inds=inds+np.array([[0,1,nx+2,0,nx+2,nx+1]],'u4')
    return ctx.vertex_array(meshes[k],[(ctx.buffer(coords.tobytes()),'2f','uv')],ctx.buffer(inds.tobytes()))
def update(p,**props):
    for u,v in props.items():
        if u in p:p[u].value=v
def init(width):
    global W,H,gbuf,composite,resolve
    W=width;H=round(width*9/16)
    for p in (*meshes,bg,post,final):update(p,resolution=(W,H))
    def tex(fmt='f2',d=4):
        t=ctx.texture((W,H),d,dtype=fmt)
        t.repeat_x=t.repeat_y=False
        t.filter=(m.NEAREST,m.NEAREST)
        return t
    gbuf=ctx.framebuffer([tex(),tex()],depth_attachment=ctx.depth_renderbuffer((W,H)))
    composite=ctx.framebuffer([tex()])
    resolve=ctx.framebuffer([tex('f1')])
    update(post,diffuseMap=0,aux=1)
    update(final,composite=0)
def sample(t,j,weight):
    gbuf.use()
    ctx.disable(m.DEPTH_TEST|m.BLEND)
    gbuf.clear(0.,0.,0.,0.,depth=1.)
    update(bg,b=t,jitter=j)
    quad[bg].render(vertices=3)
    ctx.enable(m.DEPTH_TEST)
    def draw(k,nx,ny,N=1,c=1,oy=0):
        p=meshes[k]
        update(p,b=t,jitter=j,countX=c,offsetY=oy)
        surface(k,nx,ny).render(instances=N)
    if 1.921<t<8:draw(1,288,544)
    if t<8 or t>=51.85:draw(0,160,100)
    if 8<=t<16:
        if t<8.8:cnt,k=9,112
        elif t<9.54:cnt,k=23,60
        elif t<10.46:cnt,k=41,40
        elif t<14:cnt,k=65,36
        else:cnt,k=65,32
        nrows=cnt if t<14.36 else 51
        draw(0,k,k//2+2,cnt*nrows,cnt,nrows//2)
    if 16<=t<22.68:draw(0,56,32,65)
    if 19.7<=t<30.78:draw(2,800,104)
    if 30.78<=t<56.21:draw(3,128,32,82)
    ctx.disable(m.DEPTH_TEST)
    composite.use()
    ctx.enable(m.BLEND)
    ctx.blend_func=m.ONE,m.ONE
    for i,tex in enumerate(gbuf.color_attachments):tex.use(i)
    update(post,b=t,jitter=j,weight=weight)
    quad[post].render(vertices=3)
    ctx.disable(m.BLEND)
def render(t,samples=3,blur=.39):
    composite.use();composite.clear()
    for k in range(samples):
        z=(k+.5)/samples-.5
        jt=(z,((k*({16:7,12:5,10:3,20:9,8:3}.get(samples,samples//2+1)))%samples+.5)/samples-.5) if samples!=4 else ((-.375,-.125),(.125,-.375),(.375,.125),(-.125,.375))[k]
        sample((t+blur*z/(fps*beat))%64,jt,1./samples)
    resolve.use()
    img=composite.color_attachments[0]
    img.build_mipmaps(max_level=5)
    img.filter=m.LINEAR_MIPMAP_NEAREST,m.LINEAR
    img.use(0);update(final,b=t)
    quad[final].render(vertices=3)
    return resolve.read(components=3,alignment=1)
def sheet(beats,width,n,out,ss=1):
    init(width)
    rows=[]
    timer=time.time()
    for t in beats:
        img=np.frombuffer(render(t,ss),dtype='uint8').reshape(H,W,3)[:,:,::-1].copy()
        cv2.putText(img,'%g'%t,(8,23),0,.55,(120,210,40),1,cv2.LINE_AA)
        rows.append(img)
    while len(rows)%n:rows.append(np.zeros_like(rows[-1]))
    cv2.imwrite(out,np.vstack([np.hstack(rows[i:i+n]) for i in range(0,len(rows),n)]),[cv2.IMWRITE_JPEG_QUALITY,96])
    print('time',time.time()-timer,flush=True)
def movie(w,ss,out,start=0,stop=1800):
    init(w)
    cmd=['ffmpeg','-v','warning','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(fps),'-i','-','-vf','scale=in_range=full:out_range=tv:out_color_matrix=bt709,format=yuv420p','-c:v','libx264','-preset','fast','-crf','14','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-threads','10','-an',out]
    encoder=sp.Popen(cmd,stdin=sp.PIPE)
    st=time.time()
    for frame in range(start,stop):
        b=frame/fps/beat
        samples=20 if ss==12 and (2.31<b<7.69 or 9.3<b<14.4 or 31.65<b<41.44) else ss
        encoder.stdin.write(render(b,samples))
        if (frame-start)%60==0: print(frame,round(time.time()-st,2),flush=True)
    encoder.stdin.close()
    assert encoder.wait()==0
    print('Finished',out,round(time.time()-st,2),flush=True)
if __name__=='__main__':
    args=sys.argv[1:]
    if args[0]=='movie':movie(int(args[1]),int(args[2]),*args[3:4],*map(int,args[4:]))
    elif args[0]=='sheet':sheet([float(x) for x in args[5:]],int(args[1]),int(args[2]),args[3],int(args[4]))
    else:sheet(list(range(int(args[0]),int(args[1]))),448,4,'work/preview.jpg',2)


