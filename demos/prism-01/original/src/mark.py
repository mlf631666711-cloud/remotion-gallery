"""Hand-drawn wide wordmark. The hyphen is the same red as the dial index."""
from PIL import Image,ImageDraw,ImageFont
from pathlib import Path
import numpy as np
root=Path(__file__).resolve().parent.parent
W=3000
img=Image.new('RGBA',(W,round(W*.356)),(240,242,244,0));d=ImageDraw.Draw(img)
white=(243,245,248,255)
red=(255,37,39,255)
def outline(seq,w=14,color=white):
    curve=[]
    for p in seq:
        if len(p)==2:curve.append(p)
        else:
            a=np.array(curve[-1])
            b,c,e=np.array(p).reshape(3,2)
            for t in np.linspace(0.,1.,42)[1:]:
                curve.append(a*(1-t)**3+3*b*(1-t)**2*t+3*c*(1-t)*t*t+e*t**3)
    d.line([(X+round(x*s),30+round(y*s)) for x,y in curve],width=round(s*w),fill=color,joint='curve')
def glyph(g):
    if g in ['P','R']:
        outline([(7,101),(7,8),(60,8),(78,8,86,16,86,32),(86,35),(86,51,77,59,60,59),(8,59)])
        if g=='R':outline([(54,59),(86,103)])
        return 94
    if g=='I':
        outline([(7,1),(7,101)]);return 15
    if g=='S':
        outline([(88,8),(31,8),(14,8,7,15,7,28),(7,43,15,49,31,49),(61,49),(80,49,87,56,87,71),(87,87,78,94,62,94),(4,94)])
        return 94
    if g=='M':
        outline([(7,101),(7,8),(12,8),(54,78),(57,78),(99,8),(104,8),(104,101)],13)
        return 111
    if g=='-':
        outline([(0,55),(43,55)],14,red);return 43
    if g=='0':
        outline([(45,8),(36,8),(15,8,7,16,7,38),(7,64),(7,86,15,94,36,94),(56,94),(77,94,85,86,85,64),(85,38),(85,16,77,8,56,8),(45,8)])
        return 92
    if g=='1':
        outline([(3,25),(33,8),(38,8),(38,101)])
        return 46
s=4.18;X=7
for c in 'PRISM-01':X+=round((glyph(c)+17)*s)
# reset the baseline and width after trimming the handful of overshooting joins
box=img.getbbox()
mark=img.crop(box)
img=Image.new('RGBA',img.size,(240,242,244,0))
img.paste(mark.resize((W-8,round(438)),Image.Resampling.LANCZOS),(4,26))
d=ImageDraw.Draw(img)
font=ImageFont.truetype('C:/Windows/Fonts/msyh.ttc',130)
x=8
for a in '便携式蓝牙解码器':
    d.text((x,694),a,fill=(195,201,208,255),anchor='lm',font=font,stroke_width=1)
    x+=178
img.save(root/'work'/'type.png')

