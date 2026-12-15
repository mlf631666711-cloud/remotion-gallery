"""Moveable physical paper, ink screens, rub-down type and die-cut decals."""
from identity import *
import scipy.ndimage as nd
r=random.Random(911)
def save(im,name):im.save(ART/(name+'.png'),compress_level=2)
def die(im,w=12):return edge(edge(im,K,6),W,w)
def typeblock(s,color=Y,offset=V,font=IMP,sz=620,sl=.13,ol=13,tracking=0):
    im=lean(typeimg(s,color,font,sz,tracking=tracking),sl)
    im=edge(im,K,ol);b=Image.new('RGBA',(im.width+67,im.height+66))
    shade=solid(im,offset)
    for i in range(42,0,-2):b.alpha_composite(shade,(48-i,10+i))
    b.alpha_composite(im,(48,10))
    return edge(b.crop(b.getbbox()),K,5)
def ripline(w,h,amp,seed):
    rng=np.random.default_rng(seed);p=np.linspace(0.,1.,w)
    v=np.zeros(w)
    for n in [5,12,26,73,195,533,1251,2539,4096]:
        v+=np.interp(p,np.linspace(0.,1.,n),rng.normal(0.,1.,n))*(5/n)**.446
    return np.round(v*amp+h).astype(int)
def teared(w,h,col,amp=14,seed=1,white=0):
    ys=ripline(w,46,amp,seed)
    ye=ripline(w,h-46,amp,seed+15)
    xs=ripline(h,26,amp*.41,seed+5)
    xe=ripline(h,w-26,amp*.41,seed+8)
    a=Image.new('RGBA',(w,h));d=ImageDraw.Draw(a)
    for x in range(w):
        d.line((x,ys[x]-white, x,ye[x]+white),fill=W if white else col)
        d.line((x,ys[x],x,ye[x]),fill=col)
    for y in range(h):
        d.line((0,y,xs[y],y),fill=(0,0,0,0))
        d.line((xe[y],y,w,y),fill=(0,0,0,0))
    return a
def stock():
    # The three colour channels are independent ink, pulp and fibre controls for the GL pass.
    n=2048
    rng=np.random.default_rng(182)
    def rough(s):
        return cv2.resize(rng.standard_normal((s,s)).astype('f'),(n,n),interpolation=cv2.INTER_CUBIC)
    raw=rough(n)
    fiber=.26*rough(14)+.21*rough(60)+.17*rough(280)+.24*rough(750)+.12*rough(n)
    wear=np.zeros((n,n),np.float32)
    for j in range(58400):
        x,y=r.randrange(n),r.randrange(n)
        a=r.uniform(-pi,pi);q=r.random()**5*11+1
        cv2.line(wear,(x,y),(x+int(q*cos(a)),y+int(q*sin(a))),r.uniform(-.64,.68),1)
    for j in range(118):
        x,y=r.randrange(n),r.randrange(n)
        a=r.uniform(-pi,pi);q=r.random()**3*180+12
        cv2.line(wear,(x,y),(x+int(q*cos(a)),y+int(q*sin(a))),r.uniform(-.72,.72),r.choice([1,1,2]))
    # ridges of crumpled pulp
    from scipy.spatial import Delaunay
    fold=np.zeros_like(raw)
    for count,g in [(58,.5),(480,.21),(2923,.105)]:
        pts=rng.uniform(-90,n+90,(count,2)).astype('i')
        tri=Delaunay(pts)
        f=np.zeros_like(raw)
        for simp in tri.simplices:
            arr=pts[simp];cv2.fillConvexPoly(f,arr,r.uniform(-.53,.53))
            cv2.polylines(f,[arr],True,r.uniform(-1.,1.),r.randrange(1,5))
        fold+=g*(cv2.GaussianBlur(f,(0,0),2.3)+.32*cv2.GaussianBlur(f,(0,0),7))
    fiber+=.7*fold
    a=np.stack([raw*.177+.50,fiber*.46+.5,wear+.5],axis=-1)
    save(Image.fromarray((np.clip(a,0,1)*255).astype('uint8')),'tooth')
def tape(seed,pat=False):
    w,h=900,264
    a=teared(w,h,'#eadfbd',3,seed)
    d=ImageDraw.Draw(a)
    if pat:
        for y in range(3):
            for x in range(15):
                x0=28+57*x;y0=46+57*y
                d.rectangle((x0,y0,x0+57,y0+57),fill=K if (x+y)%2 else W)
        a.putalpha(teared(w,h,W,4,seed).getchannel('A'))
    else:
        rng=np.random.default_rng(seed)
        data=np.array(a);data[:,:,3]=np.where(data[:,:,3]>0,185,0)
        c=rng.normal(0,16,(h,w,1))+rng.normal(0,6,(h,1,1))
        data[:,:,:3]=np.clip(data[:,:,:3]+c,0,255)
        a=Image.fromarray(data)
    return a
def vinyl():
    a=Image.new('RGBA',(1600,1600));d=ImageDraw.Draw(a)
    d.ellipse((1,1,1599,1599),fill=K)
    for i in range(790,245,-5):
        box=(800-i,800-i,800+i,800+i)
        col=r.choice(['#2f2443','#281c39','#44315a','#3b2e49'])
        d.ellipse(box,outline=col,width=r.choice([1,2,3]))
        for st in [117,297]:
            d.arc(box,st+r.uniform(-6,18),st+37+r.uniform(-3,2),fill='#5d4b78',width=r.choice([1,2]))
            d.arc(box,st+44,st+49+r.random()*4,fill='#8a7da1',width=1)
    d.ellipse((512,512,1088,1088),fill=O,outline=W,width=11)
    d.ellipse((761,761,839,839),fill=K)
    return a
def sticker(s,paper,ink,i):
    a=teared(500,551,paper,10,20+i*7,7)
    word(a,s,250,267,362,371,ink,HEAVY)
    return a
def shapes():
    # All stencils are authored with an alpha channel so the press can choose its own ink.
    a=Image.new('RGBA',(540,800));d=ImageDraw.Draw(a)
    d.polygon([(289,10),(523,16),(304,312),(490,283),(16,783),(164,417),(32,428)],W)
    save(a,'bolt')
    b=solid(a,Y);save(die(b,17),'thunder')
    for i in range(3):
        n=[4,8,21][i]
        a=Image.new('RGBA',(1060,1060));d=ImageDraw.Draw(a)
        if i==0:
            pts=[]
            for j in range(4):
                for x,y in bez([(0,-512),(24,-60),(60,-24),(512,0)]):
                    for k in range(j):x,y=-y,x
                    pts.append((530+x,530+y))
        else:pts=star(530,530,519,n,[0,.27,.759][i])
        d.polygon(pts,W);save(a,['shine','spark','burst'][i])
        if i==2:
            b=solid(a,Y)
            word(b,'01',530,509,533,482,K,IMP,0,-8)
            save(die(b),'numstar')
    a=Image.new('RGBA',(1150,970));d=ImageDraw.Draw(a)
    for i in range(2):
        box=(74+450*i,105-42*i,602+450*i,895-42*i)
        d.ellipse(box,fill=W,outline=K,width=31)
        x,y=401+450*i,525-42*i
        d.ellipse((x-110,y-219,x+99,y+226),fill=K)
        d.ellipse((x-18,y-141,x+52,y-51),fill=W)
    save(edge(a.crop(a.getbbox()),W,17),'eyes')
    a=Image.new('RGBA',(1320,610));d=ImageDraw.Draw(a)
    for i in range(5):
        offset=r.randint(0,51)
        p=bez([(32+offset,111+i*29),(95,353),(318,576),(490,409)])
        p+=bez([(490,409),(758,222),(371,33),(388,281)])
        p+=bez([(388,281),(468,641),(925,395),(1195,97)])
        d.line([(x+r.uniform(-4,4),y+r.uniform(-6,6)) for x,y in p],fill=W,width=r.randint(6,16))
    d.line([(937,134),(1227,78),(1180,353)],W,36)
    save(a,'arrow')
    a=Image.new('RGBA',(1180,240));d=ImageDraw.Draw(a)
    for i in range(8):
        d.line([(25+r.randint(0,60),122+r.randint(0,60)),(628,67+r.randint(0,45)),(1140-r.randint(0,165),56+r.randint(0,32)),(164,202-r.randint(0,41)),(949,156+r.randint(0,40))],W,r.randrange(3,11))
    save(a,'scribble')
    a=Image.new('RGBA',(1600,1120));d=ImageDraw.Draw(a)
    for j in range(3):
        pts=[]
        for i in range(300):
            v=i/299*2*pi;r0=1+r.uniform(-.004,.004)
            pts.append((780+r0*(683+j*18)*cos(v),555+r0*(418+j*34)*sin(v+j*.13)))
        d.line(pts,fill=W,width=(12,6,12)[j])
    save(a,'circle')
    a=Image.new('RGBA',(560,210));d=ImageDraw.Draw(a)
    for i in range(3):d.polygon([(i*174,5),(124+i*174,5),(210+i*174,105),(124+i*174,205),(i*174,205),(85+i*174,105)],fill=W)
    save(a,'rush')
    a=Image.new('RGBA',(760,214));d=ImageDraw.Draw(a)
    for i in range(4,753,10):d.line((i,8,i,167),W,width=r.choice([2,3,5,7,9]))
    word(a,'Z A P !    0 1    /    C I T R U S',379,192,744,31,W,MONO)
    save(a,'barcode')
    a=Image.new('RGBA',(185,185));d=ImageDraw.Draw(a)
    d.ellipse((31,31,153,153),outline=W,width=8);d.line((0,92,185,92),W,8);d.line((92,0,92,185),W,8);save(a,'cross')
    save(vinyl(),'vinyl')
    save(tape(31),'tape');save(tape(82,True),'checker')
    for i in range(4):save(teared(2048,810,W,26,i*63+2),'tear'+str(i))
    for i in range(3):save(teared(1700,390,W,12,71+i*10),'strip'+str(i))
def typebed():
    save(typeblock('0',Y,V,BLACK,723,.075,17),'zero')
    save(typeblock('糖',W,O,HEAVY,630,.115,16),'sugar')
    save(typeblock('ZER0 SUGAR'.replace('0','O'),K,V,IMP,293,.12,7,2),'zeroen')
    save(typeblock('CITRUS',Y,V,IMP,352,.16,10,1),'citrus')
    save(typeblock('POP!',Y,O,IMP,472,.167,12,2),'pop')
    for i,c in enumerate('柑橘味'):save(sticker(c,[V,Y,K][i],[W,K,O][i],i),'fruit'+str(i))
    for i,c in enumerate('气泡能量'):save(typeblock(c,[W,Y,Y,Y][i],[V,V,O,O][i],HEAVY,730,.09,13),'han'+str(i))
    for i,(s,face,sp) in enumerate([('SPARKLING ENERGY',NAR,20),('ZERO SUGAR',BLACK,7),('CITRUS',IMP,2),('ZAP!  01',IMP,0),('零糖柑橘味气泡能量饮',HEAVY,7),('ZAP! 01     /     CITRUS     /     ZERO SUGAR     /     ZAP! 01     /     CITRUS     /     ZERO SUGAR',BLACK,4),('ENERGY',IMP,1),('SPARKLING',IMP,1),('Citrus!',BRUSH,2),('气泡能量饮',HEAVY,3),('零糖',HEAVY,2),('ZAP!',IMP,-2),('01',IMP,1)]):
        save(typeimg(s,W,face,297 if i!=5 else 89,tracking=sp),'type'+str(i))
    save(die(lean(typeimg('Citrus!',V,BRUSH,390,sw=4),.12)),'cursive')
    save(typeblock('ZAP!',Y,O,IMP,640,.22,12,-4),'zaptype')
if __name__=='__main__':
    stock();shapes();typebed()
