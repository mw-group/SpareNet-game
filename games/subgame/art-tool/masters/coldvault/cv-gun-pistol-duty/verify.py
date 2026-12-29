from shared import *
from mathutils.bvhtree import BVHTree
def geometric(parts):
 for i,m in enumerate(parts):
  v=m.verts[m.tris]
  area=np.linalg.norm(np.cross(v[:,1]-v[:,0],v[:,2]-v[:,0]),axis=1)/2
  assert np.min(area)>1.e-6
  T=BVHTree.FromPolygons(m.verts.tolist(),m.tris.tolist(),all_triangles=True)
  found=[(k,l) for k,l in T.overlap(T) if not set(m.tris[k]) & set(m.tris[l])]
  if found:print('self intersect',m.name,len(found),m.verts[m.tris[list(found[0])]])
  for b in parts[:i]:
   S=BVHTree.FromPolygons(b.verts.tolist(),b.tris.tolist(),all_triangles=True)
   hit=T.overlap(S)
   if hit:
    t,u=hit[0]
    print('intersection',b.name,m.name,len(hit),np.round(m.verts[m.tris[t]],1),np.round(b.verts[b.tris[u]],1))
def checkfiles(files,parts,clips):
 tex=None
 for file,objects in zip(files,parts):
  d,read,getimg=readgl(file)
  if tex is not None:assert tex==[getimg(i) for i in range(3)]
  tex=[getimg(i) for i in range(3)]
  assert len(d['images'])==3 and len(d['materials'])==1 and all(t[:2]==b'\xff\xd8' for t in tex)
  assert len(d['meshes'])==(len(objects) if 'skins' in d else 1)
  count=0
  for m in d['meshes']:
   p=m['primitives'][0]
   a={k:read(i) for k,i in p['attributes'].items()}
   uv=a['TEXCOORD_0'];assert np.min(uv)>=0 and np.max(uv)<=1
   assert np.allclose(np.linalg.norm(a['NORMAL'],axis=1),1)
   count+=len(read(p['indices']))//3
  assert count==sum(len(o.tris) for o in objects)
  if 'skins' not in d:continue
  assert d['nodes'][:49]==arms['nodes'][:49]
  assert np.array_equal(read(d['skins'][0]['inverseBindMatrices']),readarms(0))
  assert list(clips)==[a['name'] for a in d['animations']]
  for a in d['animations']:
   samples=clips[a['name']]
   assert len(a['channels'])==98
   j=[{} for k in names]
   for c in a['channels']:
    s=a['samplers'][c['sampler']];target=c['target']
    j[target['node']][target['path']]=read(s['output'])
    assert np.allclose(read(s['input']).ravel(),np.arange(len(samples))/30.)
   for f,P in enumerate(samples):
    absolute={}
    for k,tr in zip(names,j):
     t=tf(tr['translation'][f]*1000,mat(tr['rotation'][f]))
     if k=='view':absolute[k]=tf(r=root)@t
     else:absolute[k]=absolute[parents[k]]@t
     expected=P[k]@local[k] if 39<=names.index(k)<=46 else P[k]
     assert np.max(abs(expected-absolute[k]))<.002,(a['name'],k,f,expected,absolute[k])
 print('PASS • textures identical, GLB rest transforms, per-frame reconstruction, UV bounds and unit normals')
def movement(parts,clips):
 from form import handspace
 # Test every distinct mechanical position in gun space.
 state=set();collisions=set()
 for name,poses in clips.items():
  for frame,P in enumerate(poses):
   rel={m.bone:inv(P['gun'])@P[m.bone] for m in parts}
   key=tuple(np.round(np.stack(list(rel.values())),3).flatten())
   if key in state:continue
   state.add(key)
   trees=[]
   for i,m in enumerate(parts):
    T=BVHTree.FromPolygons(pts(rel[m.bone],handspace(m.verts)).tolist(),m.tris.tolist(),all_triangles=True)
    for b,S in zip(parts[:i],trees):
     if b.bone!=m.bone and T.overlap(S):collisions.add((name,frame,b.name,m.name))
    trees.append(T)
 print('animated shell contacts',sorted(collisions))
 assert not collisions
 for name,poses in clips.items():
  for side in [0,-1]:
   k='aim-idle' if name.startswith('aim-') and (name!='aim-in' or side==-1) else 'idle'
   if (name,side) in [('away',-1),('draw',0)]:continue
   assert all(np.allclose(poses[side][j],clips[k][0][j],atol=.00001) for j in names), (name,side)
def reel(parts,clips):
 import studio
 studio.scene.cycles.samples=1
 sheets=[];maximum=(0,'');visible=[]
 for name,frames in clips.items():
  indices=np.linspace(0,len(frames)-1,7).round().astype(int)
  row=[]
  for f,pose in enumerate(frames):
   for side,(_,p,j,w,n) in zip('LR',studio.armsobjs):
    bone='upper.'+side
    B=rest[bone]
    end=p[(p-pos(B))@rot(B)[:,1]<35]
    a,b,c=pts(pose[bone]@inv(B),end).T
    slope=np.tan(np.deg2rad(32.5))
    assert not np.any((abs(a)<slope*16/9*b)&(abs(c)<slope*b)),(name,f,side)
   studio.stage(parts,pose)
   rgb=studio.render(256,144)
   a=np.mean(rgb[:,:,3]>120)
   maximum=max(maximum,(a,name+'_'+str(f)))
   if (name=='draw' and f==0) or (name=='away' and f==len(frames)-1):visible.append((name,a))
   if f in indices:row.append(studio.over(rgb,[147,147,140]))
  sheets.append(np.hstack(row))
 studio.savepix('tmp/reel.png',np.vstack(sheets))
 print('Largest visible fraction',maximum,visible)
 assert maximum[0] < 1/3 and all(a==0 for name,a in visible)
 studio.scene.cycles.samples=3
