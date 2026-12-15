"""Screen-printed direct-drive deck, circular centre label and new advertising decals."""
from paper import *
def metal_dial(size):
    x,y=np.meshgrid(np.arange(size),np.arange(size))
    r=np.hypot(x-size/2,y-size/2)/(size*.5)
    a=np.arctan2(y-size/2,x-size/2)
    g=np.clip(np.uint8(0)+125+72*np.sin(a*2+.44)+31*np.sin(a*5.)+12*np.sin(103*r)+6*np.sin(a*7.17)+np.random.default_rng(93).standard_normal(r.shape)*11.,0,255)
    px=np.stack([g*.99,g*.98,14+g*.95,255*(r<1.)],axis=-1)
    return Image.fromarray(px.clip(0,255).astype('uint8'))
def radial(d,x,y,r0,r1,ang,color,sz=4):
    a=radians(ang)
    d.line((x+r0*cos(a),y+r0*sin(a),x+r1*cos(a),y+r1*sin(a)),color,sz)
from math import radians
def platter():
    im=Image.new('RGBA',(2250,2250));d=ImageDraw.Draw(im)
    for sz,col in [(1120,K),(1109,W),(1100,K),(1032,W),(1025,K)]:
        d.ellipse((1125-sz,1125-sz,1125+sz,1125+sz),fill=col)
    for r0,n,w in [(1085,248,10),(1065,176,15),(1046,236,7)]:
        for i in range(n):radial(d,1125,1125,r0-5,r0+6,i*360/n,W,w)
    at(im,vinyl(),1125,1125,2063)
    d.ellipse((673,673,1577,1577),fill=W,outline=K,width=9)
    d.ellipse((694,694,1556,1556),fill=O,outline=K,width=7)
    for i in range(86):
        radial(d,1125,1125,380,424,360*i/86,K,4 if i%2 else 8)
    d.ellipse((739,739,1511,1511),Y,outline=K,width=12)
    for i in range(16):radial(d,1125,1125,44,379,360*i/16,O,27)
    d.ellipse((1079,1079,1171,1171),fill=K)
    at(im,metal_dial(56),1125,1125)
    at(im,logo(),1118,946,536,271,9)
    at(im,badge(),1327,1138,168,108,11)
    word(im,'C I T R U S',1125,1263,445,87,K,IMP)
    word(im,'Z E R O    S U G A R',1125,1361,379,45,K,BLACK)
    save(im,'record')
def deck():
    # Off-white screen and hard black rails against a lacquer-orange plinth
    im=Image.new('RGBA',(1950,1100));d=ImageDraw.Draw(im)
    d.rounded_rectangle((12,12,1938,1088),57,fill=K,outline=W,width=13)
    d.rounded_rectangle((35,31,1913,1059),38,fill=O)
    d.rounded_rectangle((54,49,1892,1039),31,outline=K,width=7)
    d.rectangle((59,68,290,1020),fill=Y)
    d.rectangle((301,36,1336,1053),fill=V)
    for i in range(30):
        x=1433+16*i;y=939
        d.ellipse((x,y-4,x+9,y+5),fill=K)
    for a,b in [(79,76),(79,1010),(1872,74),(1872,1010)]:
        d.ellipse((a-12,b-12,a+12,b+12),fill=K)
        d.line((a-7,b+7,a+7,b-7),W,4)
    d.rounded_rectangle((94,280,259,766),20,fill=K)
    for j in range(31):
        y=310+j*14
        d.line((108,y,119+5*(j%5==0),y),W,3)
        d.line((233,y,244,y),W,3)
    for i in (0,1):
        x=1620+134*i
        d.rounded_rectangle((x,405,x+102,852),12,fill=K)
        for j in range(24):
            y=426+17*j; d.line((x+13,y,x+89,y),W if j!=12 else Y,2 if j%3 else 5)
        d.rectangle((x+34,413,x+68,842),fill='#4e4059')
        d.rectangle((x+45,417,x+56,834),fill=K)
        word(im,'BASS' if i==0 else 'TREBLE',x+52,883,114,29,K,BLACK)
    for i in range(4):
        d.rectangle((1373+55*i,864,1410+55*i,904),fill=[K,W,Y,V][i],outline=K,width=4)
    d.ellipse((98,811,258,970),K,outline=W,width=8)
    d.ellipse((117,830,239,951),V,outline=W,width=4)
    d.polygon([(156,857),(156,920),(215,886)],W)
    word(im,'START',177,791,128,25,K,BLACK)
    d.rounded_rectangle((1363,399,1576,826),35,fill=K)
    for i in range(5):
        for j in range(9):
            x=1393+i*34;y=433+45*j
            d.ellipse((x,y,x+14,y+14),fill=V)
    word(im,'ZAP! 01',1703,167,285,106,K,IMP,-4)
    word(im,'S T E R E O',1705,270,234,34,K,BLACK,-4)
    word(im,'S I D E    A',168,247,147,31,K,BLACK)
    word(im,'S P A R K L I N G      E N E R G Y',1630,984,425,33,K,NAR)
    save(im,'deck')
    t=Image.new('RGBA',(125,100));d=ImageDraw.Draw(t)
    d.rounded_rectangle((1,1,123,98),12,fill=K)
    for i in range(7,94):
        a=int(96+136*abs(cos((i-21)*.059)))
        d.line((8,i,116,i),(a,a-7,a-10),1)
    d.rectangle((7,39,117,58),fill=K);d.rectangle((11,44,113,52),fill=Y)
    save(t,'slide')
    # Spindle
    b=metal_dial(384);d=ImageDraw.Draw(b)
    for j in range(65):radial(d,192,192,164,190,j*360/65,K,6)
    d.ellipse((33,33,350,350),outline=K,width=12)
    d.ellipse((88,88,296,296),fill=K,outline=W,width=4)
    at(b,metal_dial(170),192,192);save(edge(b,K,9),'knob')
    # S-shaped arm, local rotation centre at x=190, y=150
    a=Image.new('RGBA',(380,1660));d=ImageDraw.Draw(a)
    pts=[(190,15),(190,821)]+bez([(190,821),(190,968),(306,966),(305,1084)])+bez([(305,1084),(310,1250),(208,1265),(190,1404)])
    for dx,lw,c in [(0,61,K),(0,48,'#8f879e'),(-8,22,W),(10,7,'#332d4c')]:
        d.line([(x+dx,y) for x,y in pts],fill=c,width=lw,joint='curve')
    for y,ww in [(5,108),(62,111),(316,93),(1279,94)]:
        d.rounded_rectangle((190-ww/2,y,190+ww/2,y+50),9,fill=K)
        d.line((190-ww/2+13,y+11,190+ww/2-13,y+11),W,5)
    d.polygon([(165,1291),(260,1315),(212,1611),(71,1591),(79,1477)],K)
    d.polygon([(153,1331),(229,1350),(180,1576),(89,1550)],Y)
    d.rectangle((91,1578,193,1635),V,outline=K,width=8)
    d.line((171,1439,339,1325),K,31);d.line((167,1432,333,1321),W,9)
    for x,y in [(174,1398),(141,1516)]:d.ellipse((x-14,y-14,x+14,y+14),fill=K)
    save(a,'needle')
def copy():
    for i,s in enumerate(['开罐','开跳','冰爽','一口','零糖','柑橘味']):
        save(typeblock(s,Y if i%2==0 else W,O if i%2==0 else V,HEAVY,584,.107,16,-1),'pitch'+str(i))
    for n,s,font,col,size in [('slap','开罐就开跳',HEAVY,K,310),('ring','SPARKLING',IMP,W,384),('thirst','CITRUS',IMP,W,384),('e','ENERGY',IMP,W,384),('ice','ON ICE',IMP,W,390),('rush1','ZAP! 01',IMP,Y,383),('t1','ZERO',IMP,W,483),('t2','SUGAR',IMP,W,483)]:
        save(typeimg(s,col,font,size),'x'+n)
    # True interleaved strips on the vinyl sleeve
    im=Image.new('RGBA',(1360,1370));d=ImageDraw.Draw(im)
    d.polygon([(25,23),(1332,35),(1343,1337),(11,1349)],K)
    d.polygon([(42,36),(1315,50),(1324,1319),(28,1330)],Y)
    for j in range(33):
        a=j*2*pi/33;x,y=693,868
        d.polygon([(x,y),(x+1011*cos(a),y+1011*sin(a)),(x+1017*cos(a+.079),y+1017*sin(a+.079))],O)
    d.polygon([(47,603),(541,710),(393,555),(1315,766),(1318,1317),(29,1325)],V)
    at(im,logo(),656,333,1038,494,5);at(im,badge(),1014,568,349,207,10)
    at(im,mascot(),673,924,613,657,9)
    at(im,tape(27,True),141,688,372,101,-21)
    word(im,'CITRUS   /   ZERO SUGAR',677,1273,962,61,W,BLACK)
    word(im,'01',1128,954,261,306,Y,IMP,-6)
    save(edge(im.crop((0,0,1360,1369)),W,11),'sleeve')
if __name__=='__main__':platter();deck();copy()
