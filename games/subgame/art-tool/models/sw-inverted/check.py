from proof import *
m=model()
f,g=triangles(m)
for n in lengths:
 count=Counter();a=-5
 for t in np.arange(0,lengths[n],.5 if n=='crawls' else 4):
    p=m.deformed(pose(n,t));count.update(crosses(p,f,g));a=max(a,p[:,2].max())
 print(n,count,a)
