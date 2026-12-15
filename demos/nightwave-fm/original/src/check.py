from common import *
data=[];last=None
for n in range(DURATION*FPS):
    im=Image.open(ROOT/'frames'/f'{n:04d}.png')
    arr=np.asarray(im).astype('float32')
    if n:
        delta=np.abs(arr-last)
        data.append((n,delta.mean(),(delta>56).mean(),arr.mean(),np.sum(np.max(arr,axis=-1)<8)))
    last=arr
a=np.array(data)
print('frames',a.shape,'max_black',a[:,-1].max(),'frozen',a[a[:,1]<.05,0])
for v in range(32):
    row=a[(a[:,0]>30*v)&(a[:,0]<30*(v+1))]
    print(v,'avg-max',round(row[:,1].mean(),2),round(np.max(row[:,1]),2),'peak at',int(row[np.argmax(row[:,1]),0]),'mean luma',round(row[:,3].mean(),2))
print('top transitions:',[round(x) for x in a[np.argsort(a[:,1])[-15:],0]])

