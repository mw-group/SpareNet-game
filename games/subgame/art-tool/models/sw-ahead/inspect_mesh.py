from common import *
from mathutils.bvhtree import BVHTree
from collections import Counter,defaultdict
def inspect(a,b,clips):
 def data(m):
  W=np.zeros((len(m.P),len(names)))
  for i,w in enumerate(m.W):
   for n,s in w.items():W[i,names.index(n)]=s/sum(w.values())
  return m.P@conv.T*.001,W,m.F.tolist(),np.array(names)[np.argmax(W[m.F].sum(1),axis=1)]
 A,B=data(a),data(b)
 def posed(L,d):
  p,w,F,tags=d
  M=(w@palette(L).reshape(len(names),12)).reshape(-1,3,4)
  V=(np.einsum('ijk,ik->ij',M[:,:,:3],p)+M[:,:,3])@conv
  return V,BVHTree.FromPolygons(V.tolist(),F,all_triangles=True)
 z=(b.P*.001-rest['gripR'][0])@rest['gripR'][1][:,0]
 blade=z[b.F].mean(1)>.092
 hilt=z[b.F].mean(1)<-.07
 leftset={'fingersL','handL'};rightset={'fingersR','handR'}
 for name,frames in clips.items():
  flags=defaultdict(list);dist=[];extra=[];low=[];cross=Counter()
  for t,L in enumerate(frames):
   P,ta=posed(L,A);Q,tb=posed(L,B)
   hits=ta.overlap(tb)
   if name in ['stay','talk'] and t==0:
    G=world(L)['gripR'][0]@conv
    T=Q[z>z.max()-.001].mean(0)
    leg=BVHTree.FromPolygons(P.tolist(),a.F[np.isin(A[-1],['legL','shinL'])].tolist(),all_triangles=True)
    print('Blade centreline to knee (mm)', 1000*min(leg.find_nearest(mix(G,T,t).tolist())[3] for t in np.linspace(.22,.85,101)))
   low.append([P[:,2].min(),Q[:,2].min()])
   for what in set(('blade' if blade[j] else ('pommel' if hilt[j] else 'guard'),A[-1][i],a.part[i]) for i,j in hits):
    if what[0]=='blade' or what[1] not in rightset:flags[what].append(t)
   if t%8==0 or t in [31,36,49] or name in ('stay','talk','flinch','stand'):
    bad=Counter()
    for i,j in ta.overlap(ta):
     if i>j or set(A[2][i])&set(A[2][j]):continue
     n,m=A[-1][i],A[-1][j]
     if n in leftset or m in leftset or n in rightset or m in rightset:bad[tuple(sorted([n,m]))]+=1
     cross[tuple(sorted([a.part[i],a.part[j]]))]+=1
    if bad:extra.append((t,dict(bad)))
    if name in ('talk','stay'):
     pts=P[np.unique(a.F[np.isin(A[-1],list(leftset))])]
     target=np.isin(A[-1],['legL','shinL'] if name=='talk' else ['foreR','handR'])
     tr=BVHTree.FromPolygons(P.tolist(),a.F[target].tolist(),all_triangles=True)
     dist.append((t,round(1000*min(tr.find_nearest(p.tolist())[3] for p in pts),1)))
  print(name,'collisions',[(k,min(ts),max(ts),len(ts)) for k,ts in flags.items()],'lowest',np.min(low,axis=0))
  print('hand crossings',extra[:3],'nearest hand contact (frame, mm)',min(dist,key=lambda q:q[1]) if dist else None)
  print('self hits',cross.most_common(12))
  print('jumps',max((round(angle(f[n][1].T@h[n][1]),1),i,n) for i,(f,h) in enumerate(zip(frames,frames[1:])) for n in names))
