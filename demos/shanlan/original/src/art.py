"""Draw the original etched logo, type plates, and a two-depth botanical light mask."""
from scene import *
from PIL import Image,ImageFont,ImageDraw
import cv2
def lettered(d,xy,text,path,px,tracking,ink):
    font=ImageFont.truetype(path,int(px))
    lengths=[font.getlength(c) for c in text]
    x=xy[0]-(sum(lengths)+tracking*(len(text)-1))/2
    rect=font.getbbox(text)
    for c,w in zip(text,lengths):
        d.text((x,xy[1]-(rect[1]+rect[3])/2),c,font=font,fill=ink)
        x+=w+tracking
def mountains(d,centre,size,ink,pen):
    def line(segments):
        vertices=[]
        pt=np.float64(segments[0])
        for controls in segments[1:]:
            p,q,e=np.float64(controls).reshape(3,2)
            for t in np.linspace(0,1,50):
                s=1-t
                x,y=np.float64(centre)+(pt*s**3+3*p*t*s**2+3*q*t*t*s+e*t**3-.5)*size
                vertices.append((round(x),round(y)))
            pt=e
        d.line(vertices,fill=ink,width=int(pen),joint="curve")
    line([(.018,.726),(.206,.692,.31,.262,.416,.26),(.516,.254,.575,.531,.735,.58)])
    line([(.362,.712),(.541,.689,.621,.41,.686,.405),(.775,.398,.831,.682,.982,.715)])
    line([(.664,.715),(.695,.734,.771,.746,.83,.742)])
def logo():
    m=Image.new('L',(2048,1024),0); d=ImageDraw.Draw(m)
    mountains(d,(1024,360),1040,255,20)
    lettered(d,(1024,814),"SHANLAN",fonts()[1],169,65,255)
    return m.tobytes()
def seal(d,x,y,s):
    ink=(158,55,37,244); ix=(246,226,196,252)
    rnd=np.random.default_rng(42)
    # Relief seal with an asymmetrical ink edge.
    d.rounded_rectangle((x-s/2,y-s/2,x+s/2,y+s/2),s*.11,fill=ink)
    mountains(d,(x,y-s*.035),s*.89,ix,s*.047)
    d.line((x-.29*s,y+s*.31,x+.28*s,y+s*.31),fill=ix,width=max(1,int(.035*s)))
    for _ in range(96):
        xx=x+rnd.uniform(-.48,.48)*s
        yy=y+rnd.uniform(-.48,.48)*s
        rr=rnd.uniform(.002,.019)*s
        d.ellipse((xx-rr,yy-rr,xx+rr,yy+rr),fill=(158,55,37,int(rnd.integers(26,150))))
def typeplate(which):
    im=Image.new("RGBA",(3840,2160)); d=ImageDraw.Draw(im)
    song,roman,medium=fonts()
    light=(253,246,226,255)
    dark=(37,40,36,255)
    if which==5:
        cx=1020
        lettered(d,(cx,769),"山岚",song,268,62,dark)
        seal(d,cx+360,688,73)
        lettered(d,(cx,1020),"SHANLAN",roman,69,29,dark)
        lettered(d,(cx,1186),"智能陶瓷超声波香薰机",medium,60,11,(41,41,37,255))
    if which in (0,4):
        x=636 if which==0 else 3136
        y=648 if which==0 else 612
        col=dark if which==0 else light
        for j,c in enumerate(('风过疏窗' if which==0 else '一缕成岚')):
            lettered(d,(x,y+j*137),c,medium,88,0,col)
        seal(d,x,y+556,55)
    return im.tobytes()
def canopy(n=3072):
    """Two independent planes at the window. Their displacement is evaluated in light space."""
    out=[]
    for stage in range(2):
        rng=np.random.default_rng(294+stage*137)
        m=np.zeros((n,n),dtype='uint8')
        def screen(pts):
            return np.rint(np.array(pts)*n/12+n*.5).astype(np.int32)
        def leaf(x,y,theta,size,shade,width):
            u=np.linspace(0,1,15)
            curve=rng.uniform(-.22,.22)
            C=np.array([x,y])+size*np.outer(u,[cos(theta),sin(theta)])
            C+=size*np.outer(4*curve*u*(1-u),[-sin(theta),cos(theta)])
            W=size*width*np.outer(np.power(np.sin(u*np.pi),.83)*(1.15-.4*u),[-sin(theta),cos(theta)])
            cv2.fillPoly(m,[screen(np.vstack([C+W,(C-W)[::-1]]))],shade,lineType=cv2.LINE_AA)
        def spray(x,y,a,scale):
            sign=rng.choice([-1,1]); base=rng.uniform(-.27,.27)+a
            for i in range(rng.integers(4,9)):
                direction=base+sign*(i%2*2-1)*(i*.17+rng.uniform(.06,.31))
                direction+=.29*sin(np.pi/2-direction)
                mag=scale*rng.uniform(.34,.84)
                leaf(x+scale*cos(a)*i*.053,y+scale*sin(a)*i*.053,direction,mag,int(rng.integers(168,256)),rng.uniform(.059,.132))
        def branch(x,y,a,L,w,depth):
            k=rng.uniform(-.4,.38)
            N=10
            A=a
            for j in range(N):
                prev=screen([x,y])
                A+=rng.normal(k/N,.065)
                x+=L*cos(A)/N;y+=L*sin(A)/N
                cv2.line(m,tuple(prev),tuple(screen([x,y])),246,max(1,int(w*n/12*(1-.65*j/N))),cv2.LINE_AA)
                if j in (3,7,9) and depth>0:
                    angle=A+((1 if j==3 else -1)*rng.uniform(.43,1.12) if j<9 else rng.uniform(-.29,.33))
                    branch(x,y,angle,L*rng.uniform(.39,.66),w*.5,depth-1)
                if depth==0 and j in (4,9):spray(x,y,A,rng.uniform(.55,1.03))
        if stage==0:
            branch(-6.2,2.9,-.36,2.5,.145,3)
            branch(6.25,4.7,-2.6,3.07,.133,3)
            branch(5.6,-5.2,2.53,2.37,.109,3)
            branch(-5.7,-4.5,.38,2.45,.14,3)
        else:
            branch(-5.7,-1.3,-.16,2.6,.127,3)
            branch(5.8,1.1,3.24,2.55,.128,3)
            branch(-.7,6.2,-1.19,2.9,.17,3)
        out.append(m)
    return np.dstack(out).tobytes()
def porcelain(n=2048):
    rng=np.random.default_rng(528)
    base=rng.normal(128,35,(n,n))
    # A mixture of gaussian heights gives two grades of mineral inclusion.
    dots=np.zeros((n,n),np.uint8)
    for i in range(15594):
        x,y=rng.integers(0,n,2); r=rng.uniform(.2,1.3)*(1 if i>1103 else 1.78)
        cv2.circle(dots,(int(x*4),int(y*4)),int(r*4),int(rng.integers(55,249)),-1,cv2.LINE_AA,shift=2)
    return np.dstack((np.clip(base,0,255).astype('uint8'),dots)).tobytes()
