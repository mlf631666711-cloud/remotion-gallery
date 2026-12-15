from pathlib import Path
import sys,subprocess
import numpy as np
from PIL import Image,ImageDraw,ImageFont
import cv2
root=Path(__file__).resolve().parent.parent
def sheet(frames,filename='proof/contact.jpg',w=418,col=4):
    h=round(w*9/16)
    out=Image.new('RGB',(col*w,(h+20)*((len(frames)+col-1)//col)),(9,10,11))
    dr=ImageDraw.Draw(out);font=ImageFont.truetype('C:/Windows/Fonts/consola.ttf',14)
    for i,(t,f) in enumerate(frames):
        x,y=i%col*w,i//col*(h+20)
        a=f if isinstance(f,Image.Image) else Image.open(f)
        out.paste(a.resize((w,h),Image.Resampling.LANCZOS),(x,y))
        dr.text((x+7,y+h+2),str(t),fill='#a7aab2',font=font)
    out.save(root/filename,quality=93,subsampling=0)
def files(ts):return [(t,root/'proof'/('%06.3f.png'%t)) for t in ts]
def scan(name,ts=None,skip=0,w=420,col=4,dest='proof/contact.jpg'):
    cap=cv2.VideoCapture(str(root/name));fps=cap.get(cv2.CAP_PROP_FPS);count=int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
    if ts is None:ts=np.arange(0,count,skip)/fps
    frames={}
    target={min(round(float(t)*fps),count-1) for t in ts}
    for i in range(count):
        ret=cap.grab()
        if not ret:break
        if i in target:
            _,a=cap.retrieve()
            frames[i]=Image.fromarray(cv2.resize(a,(w,round(w*9/16)),interpolation=cv2.INTER_AREA)[:,:,::-1])
    cap.release()
    sheet([(f'{j/fps:5.3f}',a) for j,a in frames.items()],dest,w,col)
if __name__=='__main__':
    if sys.argv[1].endswith('.mp4'):scan(sys.argv[1],skip=int(sys.argv[2]))
    else:sheet(files([float(t) for t in sys.argv[1:]]))

