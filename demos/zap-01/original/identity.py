"""Original cut-paper lettering and tri-colour can wrap. Dimensions in print units."""
from pathlib import Path
import math,random,os
from PIL import Image,ImageOps,ImageDraw,ImageFont,ImageChops,ImageFilter
import numpy as np
import cv2
from math import sin,cos,pi
ROOT=Path(__file__).resolve().parent
ART=ROOT/'art'
LOC=Path(os.environ.get('LOCALAPPDATA',''))/'Microsoft/Windows/Fonts'
F="C:/Windows/Fonts/"
HEAVY=str(LOC/'SourceHanSansCN-Heavy#1.otf')
CN=str(LOC/'优设标题黑_猫啃网.ttf')
DIN=str(LOC/'DIN-Black-2.otf')
ITAL=F+'arialbi.ttf'
BLACK=F+'ariblk.ttf'
IMP=F+'impact.ttf'
NAR=F+'ARIALNB.TTF'
BRUSH=F+'BRUSHSCI.TTF'
MONO=F+'courbd.ttf'
K='#161022';Y='#edff06';V='#6520fc';O='#ff5b08';W='#fff8e7';P='#a789ff';R='#ff3700'
def typeimg(s,col=K,face=BLACK,sz=240,sw=0,tracking=0):
    ft=ImageFont.truetype(face,sz)
    w=math.ceil(sum(ft.getlength(c)+tracking for c in s)+sz*2)
    b=Image.new('L',(w,sz*3),0); d=ImageDraw.Draw(b); u=sz
    for c in s:
        d.text((u,sz),c,font=ft,fill=255,stroke_width=sw)
        u+=ft.getlength(c)+tracking
    b=b.crop(b.getbbox()); a=Image.new('RGBA',b.size,col)
    a.putalpha(b)
    return a
def fit(img,w=None,h=None):
    if w is None: w=img.width*h/img.height
    elif h is None: h=img.height*w/img.width
    return img.resize((int(round(w)),int(round(h))),Image.Resampling.LANCZOS)
def at(canvas,img,x,y,w=None,h=None,ang=0):
    if w or h: img=fit(img,w,h)
    if ang: img=img.rotate(ang,Image.Resampling.BICUBIC,expand=True)
    canvas.paste(img,(round(x-img.width/2),round(y-img.height/2)),img.getchannel('A')) if canvas.mode=='RGB' else canvas.alpha_composite(img,(round(x-img.width/2),round(y-img.height/2)))
def word(canvas,s,x,y,w,h,col=K,face=BLACK,ang=0,track=0):
    at(canvas,typeimg(s,col,face,tracking=track),x,y,w,h,ang)
def solid(img,col):
    a=Image.new("RGBA",img.size,col); a.putalpha(img.getchannel('A'));return a
def edge(img,col,r):
    b=ImageOps.expand(img,border=r+2)
    m=cv2.dilate(np.asarray(b.getchannel('A')),cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(2*r+1,2*r+1)))
    bg=Image.new('RGBA',b.size,col);bg.putalpha(Image.fromarray(m));bg.alpha_composite(b);return bg
def lean(img,amt):
    dx=amt*img.height
    return img.transform((img.width+math.ceil(abs(dx)),img.height),Image.Transform.AFFINE,(1,amt,-max(dx,0),0,1,0),Image.Resampling.BICUBIC)
def star(x,y,r,n=12,ratio=.65,sk=0):
    return [(x+r*cos(sk+i*pi/n)*(1 if i%2==0 else ratio),y+r*sin(sk+i*pi/n)*(1 if i%2==0 else ratio)) for i in range(2*n)]
def bez(pts,n=30):
    pp=np.array(pts,dtype=float); d=len(pts)-1
    return [tuple(sum(math.comb(d,i)*(1-u)**(d-i)*u**i*a for i,a in enumerate(pp))) for u in np.linspace(0,1,n)]
def logomark():
    # Constructed, forward sheared Z / A / P / ! letterforms and a common lightning swash.
    a=Image.new('RGBA',(1410,860)); d=ImageDraw.Draw(a)
    def poly(pts):d.polygon([(x+35,y+53) for x,y in pts],fill=K)
    poly([(0,22),(400,22),(398,161),(181,466),(371,424),(328,594),(0,658),(0,499),(212,187),(0,200)])
    poly([(364,588),(446,21),(676,21),(699,558),(549,565),(554,459),(516,462),(499,571)])
    d.polygon([(x+35,y+53) for x,y in [(504,341),(564,121),(572,340)]],fill=(0,0,0,0))
    poly([(742,552),(735,21),(928,21)]+bez([(928,21),(1084,17),(1090,94),(1092,199)])+bez([(1092,199),(1095,402),(1002,404),(902,407)])+[(902,543)])
    d.polygon([(x+35,y+53) for x,y in ([(900,150)]+bez([(900,150),(957,141),(957,165),(958,211)])+bez([(958,211),(956,273),(938,276),(900,278)]))],fill=(0,0,0,0))
    poly([(1134,20),(1334,0),(1215,347),(1080,348)])
    poly([(1081,385),(1240,382),(1209,535),(1032,539)])
    poly([(2,702),(999,564),(870,667),(1280,625),(573,781),(689,677)])
    a=lean(a.crop(a.getbbox()),.172)
    return a
def logo():
    b=logomark()
    b=edge(b,W,17)
    b=edge(b,K,12)
    a=Image.new('RGBA',(b.width+110,b.height+100))
    for i in range(66,0,-3):
        a.alpha_composite(solid(b,K if i>=49 else V),(75-i,10+i))
    a.alpha_composite(b,(75,10))
    return a.crop(a.getbbox())
def mascot():
    # A tangerine with a wedge for a grin, and two lightning reflections.
    a=Image.new('RGBA',(1024,1060));d=ImageDraw.Draw(a)
    d.polygon(bez([(470,253),(410,40),(600,22),(772,20)])+bez([(772,20),(717,183),(628,249),(470,253)]),fill=K)
    d.polygon(bez([(506,202),(524,121),(611,78),(701,69)])+[(598,147)],fill=Y)
    d.line(bez([(462,241),(467,136),(362,108)]),fill=K,width=42)
    d.ellipse((55,165,970,1020),fill=K)
    d.ellipse((76,167,944,974),fill=O,outline=K,width=29)
    for y in range(231,950,22):
        for x in range(105+(y//22%2)*11,939,22):
            if ((x-510)/417)**2+((y-564)/392)**2>1: continue
            r=max(0,min(9,((x-420)**2+(y-403)**2)**.5/10-38))
            if r>0:d.ellipse((x-r,y-r,x+r,y+r),fill=K)
    d.arc((160,236,872,916),198,243,fill='#ffb521',width=40)
    for j in range(2):
        x=148+j*387
        d.polygon([(x,447),(x+364,422),(x+332,564),(x+274,642),(x+117,645),(x+40,580)],fill=K)
        d.polygon([(x+54,474),(x+314,459),(x+191,494),(x+59,501)],fill=V)
        d.polygon([(x+192,423),(x+267,420),(x+199,505),(x+256,500),(x+110,619),(x+155,545),(x+99,557)],fill=Y)
    d.line((87,459,944,407),fill=K,width=42)
    d.line((505,510,558,500),fill=K,width=33)
    d.polygon(bez([(283,710),(464,765),(746,654),(756,613)])+bez([(756,613),(683,902),(409,920),(283,710)]),fill=K)
    d.polygon(bez([(359,748),(564,761),(696,670),(705,676)])+bez([(705,676),(671,768),(452,872),(359,748)]),fill=W)
    d.line((313,676,261,752),width=26,fill=K)
    d.polygon(star(850,423,108,4,.28,.1),fill=W)
    return edge(a.crop(a.getbbox()),W,22)
def badge():
    a=Image.new('RGBA',(456,287));d=ImageDraw.Draw(a);d.ellipse((4,4,451,282),fill=V,outline=K,width=14)
    at(a,lean(typeimg('01',W,IMP,300,tracking=-6),.12),227,142,260,178)
    return edge(a,W,11)
def label():
    rng=random.Random(11)
    a=Image.new('RGB',(3640,3000),Y);d=ImageDraw.Draw(a)
    # Screen-printed flying shards wrap uninterrupted around the cylinder.
    for color,coords in [(V,[(0,0),(1030,0),(642,541),(1192,362),(641,1305),(1072,1056),(512,2271),(0,2356)]),
                        (O,[(3640,0),(3150,0),(2608,574),(2871,477),(2450,1445),(3088,1028),(2576,1752),(3640,1561)]),
                        (O,[(0,1830),(1640,1440),(1243,1776),(2778,1331),(2338,1731),(3640,1110),(3640,3000),(0,3000)]),
                        (V,[(0,3000),(0,2190),(1509,1860),(1080,2127),(2154,1836),(1960,2030),(3320,1375),(2840,1947),(3640,1540),(3640,3000)]),
                        (K,[(80,2386),(1261,2156),(819,2337),(1304,2294),(808,2424)]),
                        (Y,[(2012,2162),(2854,1766),(2603,2001),(3380,1606),(2443,2211),(2615,2014)]),
                        (K,[(2275,880),(3148,87),(2795,507),(3204,324),(2590,1014),(2784,681)]),
                        (V,[(2049,621),(2642,209),(2423,489),(2670,339),(2130,926)])]:
        d.polygon(coords,color)
    for cy,cx,ra,color in [(1280,1004,499,K),(2150,2640,455,K),(615,2500,360,O),(1820,1230,386,R),(2790,1110,350,K),(750,357,418,K)]:
        for i in range(-30,30):
            for j in range(-30,30):
                x=cx+i*23+(j%2)*11;y=cy+j*21
                r=12*(1-((x-cx)**2+(y-cy)**2)**.5/ra)
                if r>.8:d.ellipse((x-r,y-r,x+r,y+r),fill=color)
    word(a,'S P A R K L I N G   /   E N E R G Y',1820,325,904,57,K,BLACK)
    d.line((1320,397,2320,397),K,10)
    at(a,logo(),1828,925,1296,927,6)
    at(a,badge(),2156,1341,397,247,10)
    word(a,'CITRUS',1530,1505,437,96,K,IMP,9,8)
    at(a,mascot(),1800,1946,755,790,9)
    for x,y,r,c in [(1340,1750,95,W),(1390,2142,53,Y),(2300,2180,97,W),(2241,1805,52,K),(1255,1565,38,W),(2408,1483,68,K),(1111,420,139,W),(2856,1712,61,W)]:
        d.polygon(star(x,y,r,4,.29,-.1),c)
    word(a,'ZERO SUGAR',1820,2505,986,189,Y,IMP,0,5)
    word(a,'零 糖 柑 橘 味 气 泡 能 量 饮',1820,2715,875,79,W,HEAVY)
    for yy in [2836,2876]:d.line((1028,yy,2650,yy),O,16)
    # small press details at the sides and repeating large type verso
    for x in [504,3170]:
        at(a,lean(typeimg('ZAP! 01',W,IMP,420),.144),x,1140,1550,504,90)
        word(a,'CITRUS   /   ZERO SUGAR',x,2250,759,61,Y,BLACK,0,6)
        for i in range(x-303,x+303,12):
            d.line((i,2380,i,2580),W,rng.choice([3,4,6,9]))
        word(a,'Z A P !    0 1',x,2663,607,52,W,MONO)
    for x in [986,2676]:
        d.line((x-30,2399,x+30,2399),W,6);d.line((x,2369,x,2429),W,6)
        d.ellipse((x-18,2381,x+18,2417),outline=W,width=5)
    # fine ink tooth
    arr=np.asarray(a,dtype=np.int16);r=np.random.default_rng(77)
    g=r.normal(0,5.5,(3000,3640,1)).astype(np.int16)
    a=Image.fromarray(np.clip(arr+g,0,255).astype('uint8'));a.save(ART/'wrap.png',compress_level=2)
    fit(a,1150).save(ROOT/'check/flat.png')
if __name__=='__main__':
    for n,f in [('mark',logomark),('logo',logo),('orange',mascot),('badge',badge)]: f().save(ART/(n+'.png'))
    label()
