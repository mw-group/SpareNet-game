# Verify the stored accessors and welded surfaces rather than relying on the source mesh.
from mathutils.geometry import closest_point_on_tri
def clearance(P,F):
 T=P[F]
 N=np.cross(T[:,1]-T[:,0],T[:,2]-T[:,0])
 area=np.linalg.norm(N,axis=1)
 assert np.min(area)>1e-10
 N=N/area[:,None]
 lengths=np.linalg.norm(T[:,1]-T[:,0],axis=1)
 tree=BVHTree.FromPolygons(P,F,all_triangles=True,epsilon=.0051)
 issues=[]
 for i,j in tree.overlap(tree):
  if i>=j or not set(F[i]).isdisjoint(F[j]) or N[i]@N[j]<.67:continue
  for a,b in [(i,j),(j,i)]:
   for w in T[a]:
    k=w-T[b,0];sep=abs(k@N[b])
    if sep>.005:continue
    q=A(closest_point_on_tri(Vector(w),*[Vector(t) for t in T[b]]))
    if np.linalg.norm(q-w)<.005:
     issues.append((a,b,round(np.linalg.norm(w-q)*1000,3),round(float(N[i]@N[j]),3)))
 print('Min edge mm',round(float(1000*min(lengths)),2),'tight',len(issues),issues[:4])
 assert min(lengths)>=.01
 assert not issues
def uvcheck(d):
 uv=d['TEXCOORD_0'].astype(float)*1024
 f=d['idx']
 # UV islands are connected by full edges. Test triangle interiors for overlap.
 tri=uv[f];lo=tri.min(1);hi=tri.max(1)
 I,J=np.where(np.triu(np.all(np.minimum(hi[:,None,:],hi[None,:,:])-np.maximum(lo[:,None,:],lo[None,:,:])>1e-6,axis=-1),1))
 A1,B1=tri[I],tri[J]
 def separating(a,b):
  e=a[:,[1,2,0]]-a
  axis=np.stack([-e[:,:,1],e[:,:,0]],-1)
  X=a@axis.transpose(0,2,1);Y=b@axis.transpose(0,2,1)
  return ((Y.min(1)>=X.max(1)-1e-5)|(X.min(1)>=Y.max(1)-1e-5)).any(1)
 assert (separating(A1,B1)|separating(B1,A1)).all()
 adjacent=collections.defaultdict(list)
 for i,face in enumerate(f):
  for j in range(3):adjacent[tuple(sorted((face[j],face[(j+1)%3])))].append(i)
 parts=components(adjacent.values())
 islands=[tri[list(ids)].reshape(-1,2) for ids in parts]
 mind=10000.
 for i,U in enumerate(islands):
  for V in islands[i+1:]:
   diff=np.maximum(0,np.maximum(V.min(0)-U.max(0),U.min(0)-V.max(0)))
   dist=np.linalg.norm(diff)
   if dist<8: print('close islands',i,[U.min(0),U.max(0)],[V.min(0),V.max(0)],dist)
   mind=min(dist,mind)
 assert mind>=8
 return len(parts),mind
def verify():
 note=['# Tidepool  /  Island finds','',
 'The comparison uses the positions, indices, UVs, names and node transforms read back from the exported GLBs and the corresponding files in `refs/`. Each row gives the **common** reference and export bounds in metres, in glTF X, Y, Z order with Y up. Shell counts join vertices split only by UVs.','','| File | Triangles / limit | Shells | Mesh object · material | Min | Max | Max Δ (mm) | Origin |','|---|---:|---:|---|---|---|---:|---|']
 imgs=set();gaps=[];total=0
 for n in names:
  print(n,end=' ')
  g,d,im=glb('out/'+n+'.glb')
  orig,ref,_=refs[n]
  for t in ('nodes','meshes','materials'):
   assert [p['name'] for p in g[t]]==[p['name'] for p in orig[t]]
  assert g['nodes']==orig['nodes']
  assert not {'skins','animations','cameras','extensions'}&g.keys()
  assert g['extensionsUsed']==['KHR_materials_unlit'] and len(g['images'])==1 and len(g['textures'])==1
  assert g['materials'][0]['pbrMetallicRoughness']['baseColorTexture']['index']==0
  assert g['images'][0]['mimeType']=='image/jpeg' and im==atlas.raw
  imgs.add(hashlib.sha256(im).hexdigest())
  assert set(d)=={'POSITION','TEXCOORD_0','NORMAL','idx','v'}
  assert np.max(abs(np.linalg.norm(d['NORMAL'],axis=1)-1))<1e-4
  P,ids=np.unique(d['v'],axis=0,return_inverse=True)
  F=ids.flatten()[d['idx']]
  assert len(F)<=budgets[n]
  shells=components(F)
  assert not check(P,F.tolist(),n)
  clearance(P,F)
  count,gap=uvcheck(d);gaps.append(gap);total+=len(F)
  bounds=lambda a:np.stack([a['POSITION'].min(0),a['POSITION'].max(0)])
  bb=bounds(d)
  diff=float(abs(bb-bounds(ref)).max())*1000
  assert diff<.001
  coords=[' '.join('%.4f'%x for x in q) for q in bb]
  node=g['nodes'][0]['name'];mat=g['materials'][0]['name']
  note.append(f'| {n} | {len(F)} / {budgets[n]} | {len(shells)} | {node} · {mat} | {coords[0]} | {coords[1]} | {diff:.3f} | Same |')
 assert len(imgs)==1
 jpeg=bpy.data.images.load(os.path.abspath('tmp/color.jpg'),check_existing=False)
 assert tuple(jpeg.size)==(1024,1024)
 print('Total triangles',total,'Minimum UV clearance (px)',min(gaps))
 note+=['','All 16 mesh and material names match. Nodes retain the original identity transform, including the elevated oranges and the underground part of mud0. Both mud states use the same generator. The one-piece can includes a handle loop and a shallow recessed mouth.','',
 f'{total:,} triangles in total. Closed oriented shells, no detected self-intersections or UV overlaps. The minimum measured gap between UV island bounds is {min(gaps):.1f} px.','',
 'Every file embeds the same 1024 × 1024 RGB JPEG at quality 98. The unlit base colour includes the painted details, ambient occlusion and highlights. Each allocated UV rectangle has 6 px of bleed on all sides.','',
 'Shared JPEG SHA-256  `'+next(iter(imgs))+'`','',
 '## Close-up limits','',
 'The glass reflections are fixed in the paint. The small claws and leaf tips look angular up close, and the rod bindings become hard to see at the far end of the game view.','',
 'Rebuild with `node blender.mjs make.py`. Use `node blender.mjs make.py review` for extra camera angles.']
 Path('out/notes.md').write_text('\n'.join(note)+'\n')
verify()
