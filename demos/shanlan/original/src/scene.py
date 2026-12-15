"""World units are 68 mm. Y is up, the maker's mark faces +Z."""
import numpy as np
from math import sin, cos, radians
from pathlib import Path
import os
ROOT=Path(__file__).resolve().parents[1]
DURATION=30
FPS=30
CUTS=[0,4.8,9.6,13.6,18.8,23.6,30]
# theta, camera pitch, distance, framed height, focus centre Y, optical shift X,Y (top-down),
# target Z, focus correction, aperture
SHOTS=[
 ((-47, 22, 5.40, 1.24, 1.635,.757,.30,0,-.15,12),(-26, 14, 6.10, 1.65, 1.635,.598,.286,0,-.12,6)),
 ((-22, 40, 9.18, 3.77, .81,.478,.544,0,-.30,3),(-5,23,8.12,3.21,.81,.495,.536,0,-.42,3.4)),
 ((-13,8,4.01,.850,.46,.636,.455,.918,.0,11),(3,3,3.48,.674,.46,.477,.435,.918,-.02,6.5)),
 ((46,31,4.47,.853,1.64,.438,.492,0,-.018,9),(20,8.5,5.92,1.47,1.64,.51,.723,0,.04,6)),
 ((-33,3.5,9.61,3.98,.85,.50,.608,0,-.15,1),(-10,6.0,8.13,3.29,.85,.50,.634,0,-.12,1)),
 ((15,13,8.09,3.04,.825,.666,.573,0,-.28,4.4),(5,9,9.32,3.56,.825,.689,.558,0,-.33,4.4))
]
def smooth(x):
    x=min(max(0.,x),1.)
    return x*x*(3-2*x)
def shot_at(t):
    return max(0,min(len(SHOTS)-1,int(np.searchsorted(CUTS,t,side="right"))-1))
def camera(t,shot=None):
    if shot is None:shot=shot_at(t)
    f=np.clip((t-CUTS[shot])/(CUTS[shot+1]-CUTS[shot]),0.,1.)
    f=float(f)
    u=f*.45+smooth(f)*.55
    if shot==5:u=1-(1.-f)**2.5
    a,b=np.asarray(SHOTS[shot])
    theta,h,d,w,cy,sx,sy,cz,df,ap=a+(b-a)*u
    if shot==0: df+=.64*(1-smooth(t/1.7))
    th,pitch=radians(theta),radians(h)
    r=np.array([cos(th),0,-sin(th)])
    z=np.array([sin(th)*cos(pitch),sin(pitch),cos(th)*cos(pitch)])
    up=np.cross(z,r)
    eye=np.array([0.,cy,cz])+d*z
    return dict(eye=eye,rightV=r,upV=up,forwardV=-z,projection=np.array([2*sx-1,1-2*sy,2*d/w]),
                focal=d+df,aperture=ap,shot=shot,progress=u,clock=float(t))
# Closed meridian from underside through the lip. Each group is a cubic Bezier.
VESSEL=[
 (.05,.174),
 (.40,.174,.58,.174,.641,.174),
 (.657,.174,.683,.179,.704,.190),
 (.858,.271,.996,.443,.996,.650),
 (.996,.912,.857,1.079,.605,1.226),
 (.368,1.364,.203,1.434,.193,1.553),
 (.191,1.577,.199,1.597,.209,1.618),
 (.214,1.628,.211,1.640,.196,1.643),
 (.182,1.646,.162,1.642,.151,1.638),
 (.119,1.626,.106,1.601,.077,1.600),
 (.066,1.600,.061,1.597,.061,1.585),
 (.061,1.58,.061,1.55,.061,1.53)]
BASE=[(.01,.002),(.30,.002,.491,.002,.551,.002),(.566,.002,.583,.009,.591,.019),
      (.614,.047,.645,.085,.674,.126),(.678,.132,.677,.138,.668,.140),(.635,.144,.60,.144,.54,.144)]
LAMP=[(.58,.137),(.612,.137,.624,.137,.633,.140),(.636,.142,.638,.15,.638,.16),
      (.638,.18,.628,.182,.6,.182)]
BRASS=[(.62,.158),(.651,.158,.667,.158,.674,.158),(.682,.158,.682,.167,.68,.168),(.673,.173,.647,.174,.592,.174)]
WELL=[(.001,1.487),(.025,1.487,.060,1.487,.061,1.499),(.061,1.51,.061,1.54,.061,1.563)]
PARTS=[('Porcelain',VESSEL,1),('Ebonised ash',BASE,2),('Diffuser ring',LAMP,3),('Champagne rim',BRASS,4),('Nozzle',WELL,5)]
def profile(pts,scale=1.):
    start=np.float64(pts[0]); spans=[]
    for controls in pts[1:]:
        p,q,e=np.float64(controls).reshape(3,2)
        n=max(4,int((np.linalg.norm(p-start)+np.linalg.norm(q-p)+np.linalg.norm(e-q))*115*scale))
        u=np.linspace(0,1,n,endpoint=False)[:,None];v=1-u
        pos=v**3*start+3*u*v**2*p+3*u**2*v*q+u**3*e
        tan=3*v**2*(p-start)+6*v*u*(q-p)+3*u**2*(e-q)
        tan/=np.linalg.norm(tan,axis=-1,keepdims=True)
        spans.append(np.hstack([pos,tan]))
        start=e
    spans.append(np.r_[e,(e-q)/np.linalg.norm(e-q)][None,:])
    return np.vstack(spans)
def lathe(pts,sections,scale=1.):
    values=profile(pts,scale)
    r,h,dr,dh=values.T[:,:,None]
    a=2*np.pi*np.arange(sections)[None,:]/sections
    s,c=np.sin(a),np.cos(a)
    vertices=np.stack([r*s,h+s*0,r*c,dh*s,-dr+s*0,dh*c],axis=-1).reshape(-1,6)
    ind=np.arange((len(values)-1)*sections,dtype='u4')
    j=np.roll(ind.reshape(-1,sections),-1,axis=1).ravel()
    quads=np.stack([ind,j,j+sections,ind+sections],axis=-1)
    return vertices.astype('f4'),quads
def world():
    objects=[]
    for _,pts,material in PARTS:
        v,q=lathe(pts,512 if material==1 else 384,.60)
        objects.append((v,q[:,[0,1,2,2,3,0]].ravel(),material))
    for xyz,n,mat in [([[-36,0,30],[36,0,30],[36,0,-3.9],[-36,0,-3.9]],[0,1,0],0),
                      ([[-36,-11,-3.9],[36,-11,-3.9],[36,40,-3.9],[-36,40,-3.9]],[0,0,1],6)]:
        objects.append((np.hstack((xyz,[n]*4)).astype('f4'),np.uint32([0,1,2,2,3,0]),mat))
    return objects
def fonts():
    local=Path(os.environ.get('LOCALAPPDATA',''))/'Microsoft/Windows/Fonts'
    sys=Path(os.environ.get('WINDIR','C:/Windows'))/'Fonts'
    def choose(*items):
        for i in items:
            if i.exists():return str(i)
        raise RuntimeError('Required font missing. Set local paths in src/scene.py')
    return (choose(local/'SourceHanSerifCN-Regular-1.otf',sys/'NotoSerifSC-VF.ttf',sys/'simsun.ttc'),
            choose(sys/'BASKVILL.TTF',sys/'times.ttf'),choose(local/'SourceHanSerifCN-Medium-6.otf',sys/'STZHONGS.TTF',sys/'simsun.ttc'))
