import numpy as np
g=np.load('tmp/mesh.npz')
for k in g:globals()[k]=g[k]
if __name__=='__main__':
 for i,ps in enumerate(v[f]):
    d=np.linalg.norm(ps-np.roll(ps,1,0),axis=1)
    if d.min()<7.9:print(names[c[i]],f[i],d.round(2),ps.round().T)
