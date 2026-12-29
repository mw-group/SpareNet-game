from motion import *
arms,ad=glb('refs/arms-police.glb')
ib=read(arms,ad,0).reshape(-1,4,4).transpose(0,2,1)
tracks=np.load('tmp/actions.npz')
geo=np.load('tmp/lo.npz')
pv=[]
for j,(name,m,bn,_,_) in enumerate(json.load(open('tmp/parts.json'))):
 k=next(i for i in range(49) if arms['nodes'][i]['name']==bn)
 v=(geo[str(j)+'v']*[1,-1,1]-L[k][:3,3]*(k!=38))*.001
 pv.append((k,v))
# Skin the actual cuff / shoulder caps and all arm vertices at stow and mag exchange.
armpts=[]
for j,m in enumerate(arms['meshes']):
 def attr(k):return read(arms,ad,m['primitives'][0]['attributes'][k])
 v=attr('POSITION');i=attr('JOINTS_0');w=attr('WEIGHTS_0')
 along=np.einsum('j,ij->i',R[2+j*18][:3,1],(v@B[:3,:3])*1000-R[2+j*18][:3,3])
 armpts.append([v,i,w,along<20])
def ndc(v):
 y=v[:,2];q=v[:,:2]/(np.maximum(y,.0001)[:,None]*np.array([16/9,1])*math.tan(radians(32.5)))
 return q
def report():
 fail=[]
 for n in tracks:
  sizes=[];off=[];mag=[]
  for f,l in enumerate(tracks[n]):
   W=world(arms,l)
   ps=[]
   for k,v in pv:
    pp=v@W[k][:3,:3].T+W[k][:3,3]
    px=ndc(pp);ps.append(px)
    if k==40 and n.startswith('reload') and np.max(px[:,1])< -1:mag.append(f)
   px=np.vstack(ps);stow=(n=='draw' and f==0) or (n=='away' and f==12)
   if stow:print('stowed',n,px[:,1].max())
   sizes.append((np.clip(px,-1,1).max(0)-np.clip(px,-1,1).min(0)).prod()*.25)
   for v,i,w,cap in armpts:
    use=np.ones(len(v),bool) if stow else cap
    M=((W@ib)[i[use]]*w[use,:,None,None]).sum(1)
    V=np.einsum('ijk,ik->ij',M[:,:3,:3],v[use])+M[:,:3,3]
    xy=ndc(V)
    if np.any((abs(xy)<1).all(1)&(V[:,2]>.01)):fail.append((n,f))
    if stow:print('stowed arm',n,xy[:,1].max())
  print(n,'max gun rectangle',round(max(sizes),3),'mag invisible',set(mag))
 assert not fail, fail[:8]
if __name__=='__main__':report()
