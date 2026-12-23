import numpy as np
g=np.load('tmp/poses.npz')
p=g['pose']; f=g['f'][g['t']!='staff']
q=np.vstack(p[:,np.unique(f)])
q=q[(q[:,0]>230)&(q[:,1]<50)]
a,b,c=np.moveaxis(p[:,f],2,0)
pts=[q]
for i in range(4):
 for j in range(5-i):
    t=(a*i+b*j+c*(4-i-j))*.25
    pts.append(t[(t[:,:,0]>210)&(t[:,:,1]<15)])
r=np.vstack(pts)
if __name__=='__main__':
 print('height',np.arange(-240,1,15))
 for z in list(range(435,906,20))+list(range(975,1251,25)):
    x,y,h=r[abs(r[:,2]-z)<25].T
    print(z,' '.join('%3d'%int(np.max(x+np.sqrt(np.maximum(0,25**2-(y-k)**2-(h-z)**2))-600*((y-k)**2+(h-z)**2>25**2),initial=0)) for k in np.arange(-240,1,15)))
