"""Wrap the record label around the seam. Keep the original facing for the hero."""
from identity import *
def reverse():
    a=Image.open(ART/'wrap.png').convert('RGB')
    b=ImageChops.offset(a,1820,0);d=ImageDraw.Draw(b)
    # The vertical ZAP type extends around each shoulder, flanking a linear centre seam.
    d.polygon([(1604,0),(2034,0),(2037,1649),(1599,2220)],K)
    tex=Image.open(ART/'vinyl.png')
    at(b,tex,1820,1049,657,657,0)
    d.ellipse((1581,810,2059,1288),fill=Y)
    at(b,Image.open(ART/'orange.png'),1820,1038,403,417,-6)
    for i in [1599,1916]:
        d.polygon(star(i+62,638,70,4,.26,0),Y)
        d.polygon(star(i+62,1460,70,4,.26,0),O)
    at(b,badge(),1820,437,323,207,8)
    for j in range(5):
        for s in [-1,1]:
            x=1820+s*(94-j*9);y=1610+j*68
            d.line((x,y,1820,y+56),W,width=25)
    d.rectangle((883,2158,2758,2770),V)
    for x in [930,2705]:
        for k in range(19):d.rectangle((x,2188+k*28,x+12+(k%4)*11,2199+k*28),Y)
    word(b,'S P A R K L I N G   /   E N E R G Y',1820,2240,1100,54,W,BLACK)
    word(b,'CITRUS',1820,2428,880,216,Y,IMP,0,10)
    word(b,'零 糖 柑 橘 味 气 泡 能 量 饮',1820,2641,943,78,W,HEAVY)
    d.line((1205,2731,2435,2731),O,15)
    for x in [1197,2443]:
        d.polygon(star(x,2425,111,12,.775),O)
        word(b,'01',x,2420,117,98,K,IMP)
    ImageChops.offset(b,-1820,0).save(ART/'wrap360.png',compress_level=2)
    fit(b,850).save(ROOT/'check/backlabel.jpg',quality=95)
if __name__=='__main__': reverse()
