"""Transfer the middle assembly shot to Blender. Match frame numbers in the film."""
import numpy as np
from PIL import Image
from render import levels,base,root
from sequence import *
from pathlib import Path
# Standalone product asset with frame-aligned explosion, wheel turn, and animated display
rig=[];screens=[]
for i in range(FPS*int(DURATION)):
    t=i/FPS
    j=t>=5.71
    V,p,d,a,R,w=camera(t,j)
    dx,dy=(V@np.r_[p-R[:,2]*d,1])[:2]/d
    dz=layout(t,j)
    if 5.25<t<6.92 and j:
        for g in [4,5,6,7]:dz[g]+=(175.+18.*g)*(1.-ease(t,6.27,6.92))
    rig.append([i+1,*p,*R.flatten(),36*d/w,-dx*.5,-dy*.5*9/16,d,*dz,rad(dial_angle(t))])
    vals=levels(t)
    pix=np.zeros((11,38,3))
    for k in range(11):
        amp=np.clip((vals+.13-abs(k-5))/.67,0,1)
        color=np.array([[1.,.012,.002] if j>33 or (j>24 and abs(k-5)>3.2) else [.78,.87,1.] for j in range(38)])
        pix[k,:,:]=color*amp[:,None]*np.array([ease(t,10.04+j*.01,10.19+j*.01) for j in range(38)])[:,None]
    screens.append(pix.reshape(418,3))
np.save(root/'work'/'rig.npy',np.array(rig))
Image.fromarray((np.array(screens)*255).astype('uint8')).save(root/'work'/'emit.png')

