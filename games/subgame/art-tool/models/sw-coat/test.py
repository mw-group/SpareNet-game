from tailor import *
def loadposes(refresh=False):
 if refresh or not Path('tmp/poses.npz').exists():
    keys,M=motions(File('refs/hero.glb'));np.savez('tmp/poses.npz',keys=keys,M=M)
 f=np.load('tmp/poses.npz')
 return f['keys'],f['M']
def deform(m,M):
 out=np.zeros((len(M),len(m.p),3),np.float32)
 for i in np.unique(m.j):
    ix,w=np.nonzero(m.j==i);sel=m.v[ix,w]
    if not i:continue
    out[:,ix]+=(m.p[ix]@M[:,i,:3,:3].transpose(0,2,1)+M[:,i,None,:3,3])*sel[None,:,None]
 return out
def edges(m,P,keys):
 F=m.f
 ed=np.column_stack([F.reshape(-1),np.roll(F,-1,axis=1).reshape(-1)])
 bad=Counter(map(tuple,ed))
 print(m.name,'duplicates',sum(v>1 for v in bad.values()),'open',len(boundaries(F)))
 a,b=ed.T
 r=np.linalg.norm(P[:,a]-P[:,b],axis=2)/np.linalg.norm(m.p[a]-m.p[b],axis=1)
 top=r.max(0)
 print('excess',np.sum(top>2),Counter(m.tags[top.nonzero()[0]//3][top>2]),flush=True)
 for i in top.argsort()[::-1][:5]:
    print(round(top[i],2),keys[r[:,i].argmax()],m.tags[i//3],a[i],b[i],m.p[ed[i]].round().astype(int).tolist())
 return r.max(1)
if __name__=='__main__':
 k,M=loadposes()
 for m in build():edges(m,deform(m,M),k)
