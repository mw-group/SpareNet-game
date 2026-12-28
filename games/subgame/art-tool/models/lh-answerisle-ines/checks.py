import numpy as np
from mathutils import Matrix,Quaternion,Vector
from mathutils.bvhtree import BVHTree
from mathutils.geometry import closest_point_on_tri,intersect_line_line
from inspectref import read
from collections import defaultdict,Counter
def verify(path,full=True):
 g,get=read(path); p=g['meshes'][0]['primitives'][0]
 a=p['attributes']
 xyz=get(a['POSITION']);uv=get(a['TEXCOORD_0'])*1024
 tri=get(p['indices']).reshape(-1,3)
 points,uix,idx=np.unique(xyz,axis=0,return_index=True,return_inverse=True)
 idx=idx.reshape(-1);faces=idx[tri]
 w=get(a['WEIGHTS_0']);j=get(a['JOINTS_0'])
 skin=g['skins'][0];order=skin['joints'];W=np.zeros((len(xyz),len(order)))
 for k in range(4):np.add.at(W,(np.arange(len(xyz)),j[:,k]),w[:,k])
 print('max weight count',(W>0).sum(axis=1).max(),'split inconsistency',np.abs(W-W[uix][idx]).max())
 W=W[uix]
 # calculate clearance between actual boundaries of distinct UV charts
 adj=defaultdict(set);used=Counter()
 for f in tri:
  for i,k in enumerate(f):
   adj[k].add(f[i-1]);adj[f[i-1]].add(k)
   used[tuple(sorted([f[i-1],k]))]+=1
 ids=np.zeros(len(xyz),int)-1;left=set(adj);n=0
 while left:
  q=[left.pop()]
  while q:
   k=q.pop();ids[k]=n
   q.extend(adj[k].intersection(left));left.difference_update(adj[k])
  n+=1
 bnd=np.array([f for f,count in used.items() if count==1])
 targets=np.unique(bnd)
 dif=uv[bnd[:,1]]-uv[bnd[:,0]]
 gaps=[]
 for offset in range(0,len(targets),128):
  ind=targets[offset:offset+128]
  diff=uv[ind,None]-uv[bnd[:,0]]
  t=np.clip((diff*dif).sum(2)/np.maximum((dif*dif).sum(1),1e-12),0,1)
  dist=np.linalg.norm(diff-t[:,:,None]*dif,axis=2)
  gaps.append(np.min(dist[ids[ind,None]!=ids[bnd[:,0]]]))
 chart_count=n
 print('UV charts',n,'min gap',min(gaps),'px','outer',min(uv.min(),1024-uv.max()))
 # nearest non-adjacent vertex/face and edge pairs
 V=[Vector(q) for q in points]
 tree=BVHTree.FromPolygons(V,faces,all_triangles=True,epsilon=.0021)
 vectors=[]
 for f in faces:
  va,vb,vc=[V[x] for x in f]
  vectors.append((vb-va).cross(vc-va).normalized())
 close=[]
 for i,k in tree.overlap(tree):
  if i>=k or set(faces[i]).intersection(faces[k]) or vectors[i].dot(vectors[k])<.1:continue
  A=[V[x] for x in faces[i]];B=[V[x] for x in faces[k]]
  d=min(min((closest_point_on_tri(v,*A)-v).length for v in B),min((closest_point_on_tri(v,*B)-v).length for v in A))
  for h in range(3):
   for r in range(3):
    l=intersect_line_line(A[h-1],A[h],B[r-1],B[r])
    if l and (l[0]-A[h-1]).dot(l[0]-A[h])<=0 and (l[1]-B[r-1]).dot(l[1]-B[r])<=0:
     d=min(d,(l[0]-l[1]).length)
  if d<.004:close.append((round(d*1000,3),i,k,xyz[tri[i]].mean(0).round(3),xyz[tri[k]].mean(0).round(3)))
 print('under4',len(close),sorted(close)[:8])
 if not full:return
 # Forward kinematics on the exact glTF accessors with quaternion interpolation
 inv=get(skin['inverseBindMatrices']).reshape(-1,4,4).transpose(0,2,1)
 weighted=np.concatenate([points,np.ones((len(points),1))],1)[:,None,:]*W[:,:,None]
 weighted=weighted.reshape(len(points),-1)
 nodes=g['nodes']
 def rot(v):return Quaternion([v[3],*v[:3]])
 rest=[(Vector(n.get('translation',[0,0,0])),rot(n.get('rotation',[0,0,0,1])),Vector(n.get('scale',[1,1,1]))) for n in nodes]
 def draw(changes):
  mats=[Matrix.LocRotScale(changes.get((i,'translation'),t),changes.get((i,'rotation'),r),s) for i,(t,r,s) in enumerate(rest)]
  for i in order:
   for c in nodes[i].get('children',[]):mats[c]=mats[i]@mats[c]
  matrices=np.asarray([mats[i] for i in order])@inv
  return weighted@matrices.transpose(0,2,1).reshape(-1,4)[:,:3]
 print('bind error',np.abs(draw({})-points).max())
 frames=0;hits=0
 for action in g['animations']:
  channels=[]
  for c in action['channels']:
   sam=action['samplers'][c['sampler']]
   times=get(sam['input']).ravel()
   target=c['target'];name=target['path'];vals=get(sam['output'])
   channels.append((target['node'],name,times,[rot(q) if name=='rotation' else Vector(q) for q in vals]))
  worst=[]
  maxT=max(t[-1] for i,n,t,v in channels)
  for at in np.linspace(0,maxT,round(maxT*24)+1):
   frames+=1
   ch={}
   for i,n,t,v in channels:
    h=np.searchsorted(t,at,side='right')-1
    if h<0:q=v[0]
    elif h==len(v)-1:q=v[h]
    else:
     f=float(np.clip((at-t[h])/(t[h+1]-t[h]),0,1))
     q=v[h].slerp(v[h+1],f) if n=='rotation' else v[h].lerp(v[h+1],f)
    ch[i,n]=q
   posed=draw(ch);tree=BVHTree.FromPolygons(posed,faces,all_triangles=True)
   bad=[(i,k) for i,k in tree.overlap(tree) if i<k and not set(faces[i]).intersection(faces[k])]
   if len(bad)>len(worst):worst=bad;when=at
  hits+=len(worst)
  print('GLB test',action['name'],len(worst), 'time',when if worst else '-',[(xyz[tri[i]].mean(0).round(3),xyz[tri[k]].mean(0).round(3)) for i,k in worst[:3]])
 print('frames',frames)

 if hits==0 and len(close)==0:
  with open('out/notes.md','a') as file:
   file.write(f'\n## Export checks\n\nThe closest of the {chart_count} UV islands are {min(gaps):.2f} pixels apart. No same-facing surfaces within 4 mm were detected in the rest mesh. I found no intersections between non-adjacent triangles in {frames} playback frames checked at 24 fps.\n')
