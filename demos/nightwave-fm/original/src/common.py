import os, sys, math, random, functools
from pathlib import Path
import numpy as np, cv2
from PIL import Image,ImageDraw,ImageFont,ImageFilter,ImageChops
from math import sin,cos,pi,exp,sqrt,radians,tau
from functools import lru_cache
ROOT=Path(__file__).resolve().parents[1]
W,H,FPS,DURATION=480,270,30,32
cv2.setNumThreads(1)
Y,X=np.mgrid[:H,:W].astype(np.float32)
@lru_cache(None)
def col(s):
    if type(s)!=str: return s
    return tuple(bytes.fromhex(s.lstrip('#')))
def mix(a,b,u):
    return tuple(round(x+(y-x)*u) for x,y in zip(col(a),col(b)))
def lerp(a,b,u):return a+(b-a)*u
def sat(u):return min(1,max(0,u))
def ramp(t,a,b):return sat((t-a)/(b-a))
def smooth(x):
    x=sat(x);return x*x*(3-2*x)
def ease(t,a,b):return smooth((t-a)/(b-a))
def out(t,a,b):return 1-(1-ramp(t,a,b))**3
def bell(t,c,s):return exp(-((t-c)/s)**2)
def pixel(v):return round(v)
def arrim(a):return Image.fromarray(np.clip(a,0,255).astype('uint8'))
def blit(im,sprite,x=0,y=0):
    im.paste(sprite,(round(x),round(y)),sprite if sprite.mode=='RGBA' else None)
def canvas(w=W,h=H):return Image.new('RGBA',(w,h))
def zoom(im,n=2):return im.resize((round(im.width*n),round(im.height*n)),Image.Resampling.NEAREST)
def box(d,x,y,w,h,c):
    if w>0 and h>0:d.rectangle((round(x),round(y),round(x)+round(w)-1,round(y)+round(h)-1),col(c))
def dot(d,x,y,c,rx=0,ry=None):
    if ry is None:ry=rx
    x,y,rx,ry=map(round,(x,y,rx,ry))
    if rx+ry==0:d.point((x,y),col(c))
    else:d.ellipse((x-rx,y-ry,x+rx,y+ry),col(c))
def path(d,ps,c,w=1):
    d.line([(round(x),round(y)) for x,y in ps],col(c),w,joint='curve')
def poly(d,ps,c):d.polygon([(round(x),round(y)) for x,y in ps],col(c))
def star(d,x,y,n,c,cc=None):
    x,y,n=round(x),round(y),round(n)
    if n<0:return
    if n==0:d.point((x,y),col(c));return
    box(d,x-n,y,n*2+1,1,c);box(d,x,y-n,1,2*n+1,c)
    if n>=3:
        m=round(n*.45)
        poly(d,[(x-m,y),(x,y-m),(x+m,y),(x,y+m)],cc or c)
        if n>=6:
            for a in [-1,1]:
                for b in [-1,1]:dot(d,x+a*(m-1),y+b*(m-1),c)
def gradient(stops,w=W,h=H,scale=1,dither=0):
    xs,cs=zip(*stops);cs=[col(c) for c in cs]
    if dither:
        bayer=np.array([[0,8,2,10],[12,4,14,6],[3,11,1,9],[15,7,13,5]])/16-.5
        i=np.arange(h).reshape(-1,1)+np.tile(bayer,((h+3)//4,1))[:h]*dither
    else:i=np.arange(h).reshape(-1,1)
    i=np.round(i/scale)*scale
    ar=np.stack([np.interp(i,xs,k) for k in zip(*cs)],axis=-1)
    return arrim(np.tile(ar,(1,(w+ar.shape[1]-1)//ar.shape[1],1))[:,:w])
@lru_cache(96)
def glowmask(rx,ry):
    y,x=np.ogrid[-ry:ry+1,-rx:rx+1]
    return np.maximum(0,1-((x/max(1,rx))**2+(y/max(1,ry))**2)**.61)**2
def light(im,x,y,rx,ry,c,k=1):
    if k<.002:return
    x,y,rx,ry=map(round,(x,y,rx,ry))
    l=max(0,x-rx);r=min(im.width,x+rx+1)
    t=max(0,y-ry);b=min(im.height,y+ry+1)
    if l>=r or t>=b:return
    alpha=glowmask(rx,ry)[t-y+ry:b-y+ry,l-x+rx:r-x+rx]
    v=arrim(alpha[...,None]*np.array(col(c))[None,None,:]*k)
    im.paste(ImageChops.add(im.crop((l,t,r,b)),v),(l,t))
def finish(im,strength=1,flash=0):
    a=np.asarray(im).astype(np.float32)
    e=np.maximum(0,(a[...,0]*.32+a[...,1]*.54+a[...,2]*.14-137)/118)
    b=a*e[...,None]
    glow=cv2.GaussianBlur(b,(9,9),1.7)*.28+cv2.resize(cv2.GaussianBlur(cv2.resize(b,(120,68),interpolation=cv2.INTER_AREA),(13,13),2.4),(W,H))*.6
    a=a+glow*strength*(1-a/280)
    if flash:a+= (np.array([255,251,222])[None,None]-a)*sat(flash)
    return arrim(a+.5)
PIX={'A':'0E11111F111111','B':'1E11111E11111E','C':'0F10101010100F','D':'1E11111111111E','E':'1F10101E10101F','F':'1F10101E101010','G':'0F10101711110E','H':'1111111F111111','I':'0E04040404040E','J':'0702020212120C','K':'11121418141211','L':'1010101010101F','M':'111B1515111111','N':'11191915131311','O':'0E11111111110E','P':'1E11111E101010','Q':'0E11111115120D','R':'1E11111E141211','S':'0F10100E01011E','T':'1F040404040404','U':'1111111111110E','V':'11111111110A04','W':'1111111515150A','X':'11110A040A1111','Y':'11110A04040404','Z':'1F01020408101F','1':'040C040404040E','2':'0E11010204081F','3':'1E01010E01011E','4':'02060A121F0202','5':'1F10101E01011E','6':'0E10101E11110E','7':'1F010204080808','8':'0E11110E11110E','9':'0E11110F01010E','0':'0E11131519110E','-':'0000001F000000','.':'00000000000606',':':'00040000000400','/':'01010204081010','+':'0004041F040400','!':'04040404040004',' ':'00000000000000'}
def label(d,x,y,s,c,sz=1,space=1,slant=0):
    for ch in s:
        pat=bytes.fromhex(PIX.get(ch,'00000000000000'))
        for i,row in enumerate(pat):
            for j in range(5):
                if row & (16>>j):box(d,x+j*sz+round((6-i)*slant),y+i*sz,sz,sz,c)
        x+=5*sz+space
def drawcn(d,x,y,s,c,sz=16,space=2,heavy=False):
    for ch in s:
        mask=glyph(ch,sz,heavy)
        d.bitmap((round(x),round(y)),mask,fill=col(c))
        x+=sz+space
@lru_cache(80)
def glyph(ch,sz,heavy):
    fnt=ImageFont.truetype('C:/Windows/Fonts/msyhbd.ttc' if heavy else 'C:/Windows/Fonts/simsun.ttc',sz)
    g=Image.new('L',(sz+2,sz+3));d=ImageDraw.Draw(g)
    d.text((sz//2,sz//2),ch,font=fnt,anchor='mm',fill=255)
    return g.point(lambda v:255 if v>=85 else 0)
def bez(ps,n=36):
    a=np.array(ps,dtype=float)[None,...]
    u=np.linspace(0,1,n)[:,None,None]
    while a.shape[1]>1:a=a[:,:-1]*(1-u)+a[:,1:]*u
    return [tuple(k) for k in a[:,0,:]]
def save_test(im,name,n=2):
    zoom(im,n).save(ROOT/'test'/f'{name}.png')

