import os,math
from PIL import Image,ImageDraw,ImageFont
import numpy as np
from functools import lru_cache
fontdir=os.path.join(os.environ["LOCALAPPDATA"],"Microsoft","Windows","Fonts")
@lru_cache(None)
def font(size,f="b"):
    opts={"b":"HarmonyOS_Sans_SC_Black.ttf","m":"HarmonyOS_Sans_SC_Medium.ttf","h":"SourceHanSansCN-Heavy#1.otf","d":"DIN-Black-2.otf","n":"MiSans-Demibold.ttf","a":"C:/Windows/Fonts/arialbd.ttf","c":"C:/Windows/Fonts/consolab.ttf"}
    return ImageFont.truetype(os.path.join(fontdir,opts[f]),size)
# The lettering is drawn on a 264 x 100 construction grid.
def wordmark(draw,x,y,w,color,dot=None):
    s=w/264
    def rect(a,b,c,d):
        draw.rectangle((x+a*s,y+b*s,x+c*s,y+d*s),fill=color)
    def circle(a,b,r,c):
        draw.ellipse((x+(a-r)*s,y+(b-r)*s,x+(a+r)*s,y+(b+r)*s),fill=c)
    def poly(points):
        draw.polygon([(x+i*s,y+j*s) for i,j in points],fill=color)
    rect(11,10,35,69)
    rect(0,29,52,49)
    poly([(11,67),(35,67),(35,72),(36,75),(40,77),(52,77),(52,98),(37,98),(29,97),(21,94),(15,88),(12,81)])
    rect(62,29,86,98)
    if dot!=False:circle(74,13,13,dot if dot else color)
    rect(98,3,122,98)
    poly([(119,57),(143,29),(172,29),(144,60),(174,98),(144,98),(128,76),(119,86)])
    # open counter
    box=[x+168*s,y+27*s,x+244*s,y+100*s]
    draw.ellipse(box,outline=color,width=max(1,int(s*23)))
    if dot!=False:circle(255,90,8,dot if dot else color)
    else: circle(255,90,8,color)
px=lambda i:float(i)
padxs=[-2.46,-.82,.82,2.46]
padys=[-.58,-1.72]
def decals():
    dim=4096; sc=dim/8
    out=Image.new('RGBA',(dim,dim),(0,0,0,0))
    d=ImageDraw.Draw(out)
    def p(x,y):return (int((4+x)*sc),int((4-y)*sc))
    ink=(38,38,35,255)
    light=(250,248,231,255)
    red=(255,66,14,255)
    def text(x,y,H,msg,col=ink,face="m",anchor="mm"):
        d.text(p(x,y),msg,fill=col,font=font(round(sc*H),face),anchor=anchor)
    def line(points,col,w):
        d.line([p(*c) for c in points],fill=col,width=max(1,int(sc*w)),joint='curve')
    def disk(x,y,r,col,w=0):
        box=(*p(x-r,y+r),*p(x+r,y-r))
        if w==0:d.ellipse(box,fill=col)
        else:d.ellipse(box,outline=col,width=round(w*sc))
    def rr(x,y,sx,sy,col,r=.015):d.rounded_rectangle((*p(x-sx,y+sy),*p(x+sx,y-sy)),radius=r*sc,fill=col)
    wordmark(d,*p(-3.18,.247),.70*sc,ink,red)
    text(-2.245,.097,.117,"POCKET   DRUM   MACHINE",ink,"a","lm")
    text(2.65,.098,.126,"S – 08",ink,"a")
    for k in range(3):
        line([(2.986+.063*k,.045),(3.033+.063*k,.154)],ink,.027)
    for i in range(37):
        a=math.radians(215-250*i/36)
        x,y=math.cos(a),math.sin(a)
        if i%6==0: r=.965; w=.022
        else:r=.927;w=.012
        line([(2.394+x*.862,1.224+y*.862),(2.394+x*r,1.224+y*r)],ink,w)
    text(1.735,.55,.17,"−",ink,"b")
    text(3.052,.55,.17,"+",ink,"b")
    # pad index, icons and hot cue marks
    for i in range(8):
        x,y=padxs[i%4],padys[i//4]
        c=ink if i not in (3,7) else light
        text(x-.516,y+.26,.119,'0'+str(i+1),c,'a')
        if i==0:
            disk(x,y,.19,c)
            disk(x,y,.232,c,.014)
        if i==1:
            for j,l in enumerate([.068,.125,.207,.147,.075]):
                rr(x+(j-2)*.091,y,.032,l,c,.032)
        if i==2:
            for k in range(3):line([(x-.23+k*.154,y-.158),(x-.072+k*.154,y+.158)],c,.066)
        if i==3:
            for j in range(2):
                for k in range(2):rr(x-.106+j*.212,y-.106+k*.212,.087,.087,c,.023)
        if i==4:
            line([(x+i*.004,y+.103*math.sin(i*.004*18)) for i in range(-69,70)],c,.059)
        if i==5:
            for k in [-1,0,1]:disk(x+k*.205,y,.075,c)
        if i==6:
            disk(x,y,.209,c,.056)
            disk(x,y,.086,red)
        if i==7:
            d.polygon([p(x-.103,y+.216),p(x+.223,y),p(x-.103,y-.216)],fill=c)
    # ink printed along lower chassis edge
    text(-2.45,-3.058,.095,"PHONES",ink,"a")
    text(-.61,-3.058,.092,"USB-C",ink,"a")
    text(2.23,-3.05,.096,"MIDI",ink,"a")
    text(1.025,-3.05,.083,"•   •   •",ink,"a")
    return out
def typecard(txt,height=360,face="h",tracking=0):
    if txt=="logo":
        art=Image.new('L',(2112,800))
        wordmark(ImageDraw.Draw(art),0,0,2112,255,False)
        return art
    f=font(height,face)
    wi=int(sum(f.getlength(c)+height*tracking for c in txt))
    art=Image.new('L',(wi+height,height*2))
    d=ImageDraw.Draw(art)
    xx=height//2
    for c in txt:
        d.text((xx,height),c,255,font=f,anchor='lm')
        xx+=f.getlength(c)+height*tracking
    return art.crop(art.getbbox())

