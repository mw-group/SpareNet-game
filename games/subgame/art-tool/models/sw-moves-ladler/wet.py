from check import *
g=Read('out/sw-moves-ladler.glb')
p,t,j,w,uv=g.meshes[0]
idx=p[t][:,:,2].min(1)>1.85
class obj:pass
o=obj();o.T=np.vstack([t[idx],g.meshes[1][1]+len(p)]);o.labels=np.array(['rim']*sum(idx)+['liquid']*40)
for n in ['scoop','pour','open','fill','die','hurt']:
 glitch=[]
 for u in np.arange(0,lengths[n]+.01,.25):
    m=g.pose(n,u);xyz=np.vstack([g.deform(m,i) for i in range(2)])
    i,j=hits(o,xyz)
    if (o.labels[i]!=o.labels[j]).any():glitch.append(u)
 print(n,len(glitch), np.asarray(glitch)[:45])
