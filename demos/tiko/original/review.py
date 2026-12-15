from timeline import Film
from PIL import Image,ImageDraw
import sys,math
f=Film(int(sys.argv[1]))
w=f.w;h=f.h
times=[float(a) for a in sys.argv[2:]]
if not times:times=[0,.4,.8,1.3,1.6,1.92,2.42,2.8,3.12,3.45,4.23,5.23,5.8,6.3,7.,7.6,8.5,9.,9.54,9.85,10.1,10.4,11.2,11.65,12.32,13.36,13.7,14.1,14.62,15.42,16.7,17.27,17.64,18.2,18.83,19.37,20.,20.62,21.28,21.76,22.43,22.83,23.34,23.9,24.5,25.21,25.61,26.08,26.54,27.7,28.34,28.67,29.5,29.98]
nc=min(len(times),max(1,1870//w))
if len(times)>8:nc=min(nc,4)
out=Image.new('RGB',(nc*w,math.ceil(len(times)/nc)*(h+16)),(66,65,62))
d=ImageDraw.Draw(out)
for j,t in enumerate(times):
    f.frame(t)
    x=(j%nc)*w;y=(j//nc)*(h+16)
    im=f.read()
    out.paste(im,(x,y))
    d.text((x+5,y+h+1),f"{t:.3f}",fill=(255,255,255))
out.save('review.png')
