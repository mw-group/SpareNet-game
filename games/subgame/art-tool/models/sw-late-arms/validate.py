import numpy as np
def crossings(v,f):
 # segment through triangle, excluding their shared corners
 e=np.unique(np.sort(f[:,[[0,1],[1,2],[2,0]]].reshape(-1,2),axis=1),axis=0)
 p=v[e];t=v[f]
 ids=np.where(((p.max(1)[:,None]>=t.min(1))&(p.min(1)[:,None]<=t.max(1))).all(axis=2))
 P,Q=p[ids[0]].transpose(1,0,2)
 A,B,C=t[ids[1]].transpose(1,0,2)
 D=Q-P;X=B-A;Y=C-A;R=P-A
 det=lambda a,b:np.sum(a*b,axis=1)
 H=np.cross(D,Y);K=np.cross(R,X)
 d=det(X,H);k=np.where(abs(d)>1e-13,1/np.where(d!=0,d,1),0)
 u=k*det(R,H);w=k*det(D,K);z=k*det(Y,K)
 pick=(u>=-1e-7)&(w>=-1e-7)&(u+w<=1.0000001)&(z>1e-6)&(z<1-1e-6)
 return e[ids[0][pick]],f[ids[1][pick]]
if __name__=='__main__':
 from workshop import *
 for key in models:
  ms,a=build(key,None)
  v=[];f=[]
  for m in ms:
   f.extend(np.array([q for q,u in m.faces])+len(v));v.extend(m.v)
  v=np.array(v);f=np.array(f)
  ee,ff=crossings(v,f)
  print(len(ee),'crossings')
  for i,j in zip(ee[:5],ff[:5]):print(i,j,v[i].round(3).tolist(),v[j].round(3).tolist())
def uvcheck(uv):
 # strict separating axis test for interior UV overlap, chart union by matching edges
 q=uv*512.
 edges=np.roll(q,-1,axis=1)-q
 n=np.stack([-edges[:,:,1],edges[:,:,0]],axis=-1)
 area=abs(np.sum(n[:,0,:]*edges[:,1,:],axis=1))/2.
 assert min(area)>.0001
 a,b=np.where(np.triu(((q.max(1)[:,None]>q.min(1)+1.e-5)&(q.min(1)[:,None]<q.max(1)-1.e-5)).all(axis=2),1))
 ax=np.concatenate([n[a],n[b]],axis=1).transpose(0,2,1)
 s=q[a]@ax;t=q[b]@ax
 err=((s.max(1)>t.min(1)+1.e-4)&(s.min(1)<t.max(1)-1.e-4)).all(1)
 if err.sum():print('Overlap',np.c_[a[err],b[err]][:5])
 assert not err.sum()
 # measure inter-island pixel gutter (point to segment)
 from collections import defaultdict
 pairs=defaultdict(list);ad=defaultdict(list)
 for i,r in enumerate(q):
  for j in range(3):pairs[tuple(sorted([tuple(r[j]),tuple(r[j-1])]))].append(i)
 for key,P in pairs.items():
  if len(P)==2:
   a,b=P;ad[a].append(b);ad[b].append(a)
 labels={};N=0
 for i in range(len(q)):
  if i in labels:continue
  N+=1;todo=[i];labels[i]=N
  for f in todo:
   for j in ad[f]:
    if j not in labels:labels[j]=N;todo.append(j)
 E=[];L=[]
 for e,P in pairs.items():
  if len(P)==1:E.append(e);L.append(labels[P[0]])
 u,v=np.array(E).transpose(1,0,2);L=np.array(L)
 a,b=np.where(L[:,None]!=L[None,:])
 x=v[b]-u[b];y=u[a]-u[b]
 d=np.linalg.norm(y-x*np.clip((x*y).sum(1)/(x*x).sum(1),0,1)[:,None],axis=1)
 print('uv area %d%%, %d islands, min. gutter %.2fpx'%(100*sum(area)/512**2,N,d.min()))
 assert d.min()>7.99
def finalcheck():
 from workshop import models,limits
 from inspect_glb import Glb
 import collections
 for key,limit,required in zip(models,limits,[['great'],['axe'],['board'],['spool','end'],['knife'],['quilt']]):
  g=Glb('out/sw-'+key+'.glb');j=g.j
  assert not set(j)&set(['animations','skins','cameras','extensionsUsed'])
  assert len(j['images'])==len(j['materials'])==1 and j['images'][0]['mimeType']=='image/jpeg' and g.img().size==(512,512)
  assert sorted(n['name'] for n in j['nodes'])==sorted(required)
  V=[];F=[];U=[]
  for m in j['meshes']:
   assert m['name'] in required
   p=m['primitives'][0]
   assert set(p['attributes'])=={'POSITION','TEXCOORD_0','NORMAL'}
   v=g.ac(p['attributes']['POSITION']);uv=g.ac(p['attributes']['TEXCOORD_0']).astype(float)
   ids=g.ac(p['indices']).reshape(-1,3)
   if m['name']=='end':assert len(ids)<=60
   U.extend(uv[ids])
   v,index=np.unique(v,axis=0,return_inverse=True)
   F.extend(index[ids]+len(V));V.extend(v)
  v=np.array(V,float);f=np.array(F)
  print(key,len(f),'triangles',v.min(0).round(4),v.max(0).round(4))
  assert len(f)<=limit and not len(crossings(v,f)[0])
  E=collections.Counter([tuple(row) for row in f[:,[[0,1],[1,2],[2,0]]].reshape(-1,2)])
  assert all(i==1 and E[b,a]==1 for (a,b),i in E.items())
  adj=collections.defaultdict(set)
  for a,b in E:adj[a].add(b)
  seen=set();num=0
  for i in range(len(v)):
   if i not in seen:
    q=[i];seen.add(i);num+=1
    for t in q:
     for a in adj[t]-seen:q.append(a);seen.add(a)
  assert num==len(required)
  uvcheck(np.array(U))
