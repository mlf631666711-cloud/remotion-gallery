import math
import numpy as np
from design import padxs,padys
pi=math.pi
# Class ids for the finishes
BODY=1; RIM=2; DARK=3; METAL=4; GLASS=5; SCREEN=6; WELL=7; SIDE=8; TOOTH=9; CAP=10; POINTER=11; PAD=12; LED=13; LAMP=14; HALO=15; INK=16; HOLE=17; GASKET=18; BEZEL=19; FOOT=20
def make():
    vertices=[]
    indices=[]
    base=0
    def box(x,y,w,h,r,z0,z1,b,mat,part=0,n=12,nb=5,axis=0,knurl=False):
        nonlocal base
        b=min(b,(z1-z0)*.499,r*.999)
        ca=np.concatenate([np.linspace(a*pi/2,(a+1)*pi/2,n+1) for a in range(4)])
        if abs(w-2*r)<.0001 and abs(h-2*r)<.0001:
            ca=np.arange(4*n)*pi/(2*n)
            ctr=np.zeros((4*n,2))
        else:
            ctr=np.repeat([[w*.5-r,h*.5-r],[-w*.5+r,h*.5-r],[-w*.5+r,-h*.5+r],[w*.5-r,-h*.5+r]],n+1,axis=0)
        dr=np.stack([np.cos(ca),np.sin(ca)],axis=-1)
        if knurl:
            tooth=96
            diff=.0080*(np.cos(ca*tooth)-1.)
            na=ca+np.arctan(.008*tooth*np.sin(ca*tooth)/r)
            dn=np.stack([np.cos(na),np.sin(na)],axis=-1)
        else:
            diff=np.zeros_like(ca); dn=dr
        m=len(ca)
        for j,a in enumerate(np.concatenate([np.linspace(-pi/2,0,nb+1),np.linspace(0,pi/2,nb+1)])):
            pos=ctr+dr*(r+diff[:,None]-b*(1-math.cos(a)))
            Z=(z0+b if j<=nb else z1-b)+b*math.sin(a)
            xyz=np.column_stack([pos[:,0]+x,pos[:,1]+y,np.full(m,Z)])
            nor=np.column_stack([dn*math.cos(a),np.full(m,math.sin(a))])
            if axis==1:
                xyz=xyz[:,[0,2,1]];xyz[:,1]*=-1
                nor=nor[:,[0,2,1]];nor[:,1]*=-1
            if axis==2:
                xyz=xyz[:,[2,0,1]]
                nor=nor[:,[2,0,1]]
            uv=pos/[w,h]+.5
            if j==0:
                indices.append(np.column_stack([np.full(m-2,base),base+np.arange(2,m),base+np.arange(1,m-1)]))
            else:
                v=base+np.arange(m)
                vn=base+(np.arange(m)+1)%m
                indices.append(np.column_stack([v-m,vn-m,v]))
                indices.append(np.column_stack([vn-m,vn,v]))
            if j==nb*2+1:indices.append(np.column_stack([np.full(m-2,base),base+np.arange(1,m-1),base+np.arange(2,m)]))
            vertices.append(np.column_stack([xyz,nor,uv,np.full(m,mat),np.full(m,part)]))
            base+=m
    def disc(x,y,z,r,h,b,mat,part=0,n=32,nb=5,axis=0,knurl=False):
        box(x,y,r*2,r*2,r,z,z+h,b,mat,part,n,nb,axis,knurl)
    # contoured two-piece enclosure
    box(0,0,7.295,4.955,.592,-.47,-.093,.153,RIM,n=30,nb=10)
    box(0,0,7.29,4.95,.59,-.185,.024,.03,GASKET,n=28)
    box(0,0,7.32,4.98,.604,-.070,.45,.117,BODY,n=30,nb=10)
    for x in [-2.81,2.81]:
        for y in [-1.9,1.9]:disc(x,y,-.515,.27,.06,.02,FOOT,n=14)
    # inset window
    box(-1.29,1.233,4.059,1.847,.288,.425,.458,.016,WELL,n=24)
    box(-1.29,1.233,4.017,1.805,.271,.447,.49,.020,BEZEL,n=24)
    box(-1.29,1.233,3.965,1.756,.247,.464,.507,.021,GLASS,n=24)
    box(-1.29,1.233,3.65,1.437,.134,.495,.509,.006,SCREEN,n=16,nb=1)
    for k in range(8):
        box(1.124,1.233+(k-3.5)*.173,.446,.089,.044,.427,.453,.012,WELL,n=6,nb=2)
        box(1.124,1.233+(k-3.5)*.173,.401,.060,.03,.451,.455,.002,HOLE,n=6,nb=1)
    # rotary encoder
    x=2.394; y=1.224
    disc(x,y,.408,.831,.053,.02,WELL,n=55)
    disc(x,y,.455,.792,.063,.021,DARK,n=55)
    disc(x,y,.481,.739,.099,.025,METAL,9,n=55)
    disc(x,y,.527,.755,.382,.032,TOOTH,9,n=192,nb=5,knurl=True)
    disc(x,y,.825,.752,.148,.066,CAP,9,n=70,nb=12)
    disc(x,y,.947,.681,.0269,.012,CAP,9,n=64,nb=3)
    box(x,y+.526,.075,.222,.037,.971,.975,.001,POINTER,9,n=10,nb=1)
    # sequencer lights
    for i in range(8):
        box(.12+.278*i,.093,.176,.065,.032,.437,.453,.006,WELL,n=6,nb=2)
        box(.12+.278*i,.093,.144,.037,.018,.451,.459,.003,LAMP,10+i,n=6,nb=2)
    # soft keys
    for i in range(8):
        x=padxs[i%4];y=padys[i//4]
        box(x,y,1.551,1.02,.212,.405,.455,.015,WELL,0,n=13,nb=3)
        box(x,y,1.522,.991,.195,.45,.461,.005,HALO,i+1,n=13,nb=2)
        box(x,y,1.453,.931,.168,.342,.663,.108,PAD,i+1,n=19,nb=9)
        box(x+.514,y+.258,.162,.044,.022,.660,.665,.002,LED,i+1,n=8,nb=2)
    # machined side components
    def port(x):
        for radius,z,h,mt in [(.187,2.468,.034,WELL),(.163,2.5,.014,METAL),(.123,2.511,.01,HOLE)]:
            disc(x,.169,z,radius,h,.008,mt,n=15,nb=3,axis=1)
    port(-1.84)
    port(2.81)
    box(0,.16,.636,.247,.122,2.47,2.502,.01,WELL,n=12,axis=1)
    box(0,.16,.601,.212,.105,2.496,2.506,.004,METAL,n=12,axis=1)
    box(0,.16,.573,.180,.09,2.502,2.51,.003,HOLE,n=12,axis=1)
    box(0,.16,.415,.044,.02,2.506,2.517,.005,DARK,n=6,axis=1)
    for h in [-1.5,1.5]:
        disc(h,.143,3.64,.115,.026,.008,WELL,n=12,axis=2)
        disc(h,.143,3.65,.077,.023,.008,METAL,n=12,axis=2)
        box(h,.143,.082,.023,.011,3.67,3.674,.001,HOLE,n=3,axis=2)
    box(0,.14,1.18,.224,.112,3.64,3.672,.011,WELL,n=10,axis=2)
    box(0,.14,1.121,.173,.086,3.65,3.71,.027,DARK,n=10,axis=2)
    return np.vstack(vertices).astype('f4'),np.vstack(indices).astype('i4')

