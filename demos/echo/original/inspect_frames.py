import render as r
import numpy as np,cv2
r.init(480)
imgs=[np.frombuffer(r.render(x/r.fps/r.beat,2),np.uint8).reshape(r.H,r.W,3).copy() for x in range(1800)]
l1=np.array([cv2.absdiff(i,imgs[j-1]).mean() for j,i in enumerate(imgs)])
spike=l1/(.5+np.median(np.array([np.roll(l1,k) for k in range(-6,7)]),axis=0))
for a in (l1,spike):
 print([(int(i),round(float(i)/r.fps/r.beat,3),round(float(l1[i]),3),round(float(spike[i]),2)) for i in np.argsort(a)[::-1][:18]],flush=True)
print(l1[0])
np.savetxt('work/diff.csv',np.array([l1,spike]).T,delimiter=',')
