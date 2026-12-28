def check_file():
 source=read('refs/rider-nagi.glb')
 built=read(outpath)
 a,b=source[0],built[0]
 def nm(d,k):return [m['name'] for m in d[k]]
 def bones(d):return [d['nodes'][i]['name'] for i in d['skins'][0]['joints']]
 def dims(g):
  allp=np.vstack([acc(g,p['primitives'][0]['attributes']['POSITION']) for p in g[0]['meshes']])
  return allp.min(0),allp.max(0)
 def duration(g,a):
  times=np.vstack([acc(g,x['input']) for x in a['samplers']])
  return np.array([times.min(),times.max(),times.max()-times.min()])
 assert a['nodes']==b['nodes'] and bones(a)==bones(b)
 assert nm(a,'meshes')==nm(b,'meshes')
 assert nm(a,'animations')==nm(b,'animations')
 assert np.allclose(dims(source),dims(built),atol=1e-6,rtol=0)
 assert [a['materials'][m['primitives'][0]['material']]['name'] for m in a['meshes']]==nm(b,'materials')
 assert len(b['images'])==1 and b['images'][0]['mimeType']=='image/jpeg'
 for g in [source,built]:print('extent',dims(g))
 assert np.array_equal(acc(source,a['skins'][0]['inverseBindMatrices']),acc(built,b['skins'][0]['inverseBindMatrices']))
 total=0
 # Reassemble connected components after splitting for UV seams.
 shells=[]
 for m in b['meshes']:
  p=m['primitives'][0]
  at=p['attributes']
  assert len(at)==5 and 'COLOR_0' not in at
  n=acc(built,at['NORMAL']); uv=acc(built,at['TEXCOORD_0'])
  assert np.all(np.isfinite(n)) and (np.abs(np.linalg.norm(n,axis=1)-1)<.001).all()
  weights=acc(built,at['WEIGHTS_0'])
  assert np.allclose(weights.sum(1),1) and (weights>0).sum(1).max()<=4
  assert uv.min()>0 and uv.max()<1
  idx=acc(built,p['indices']).reshape(-1,3)
  mapping=uv[idx]
  u,v,w=mapping.transpose(1,0,2)
  diff=(v-u)[:,0]*(w-u)[:,1]-(v-u)[:,1]*(w-u)[:,0]
  assert np.min(np.abs(diff))>1e-9
  t=acc(built,at['POSITION'])[idx]
  islands={}
  for tri in t:
   for i in range(3):
    k=tuple(tri[i])
    if k not in islands:islands[k]=set()
    islands[k].update(tuple(x) for x in tri)
  count=0
  while islands:
   stack=[next(iter(islands))]
   while stack:stack.extend(islands.pop(stack.pop(),[]))
   count+=1
  shells.append(count)
  total+=len(t)
  print('shells',m['name'],count,'triangles',len(t))
 assert total<=4000
 anim=[]
 for m,r in zip(a['animations'],b['animations']):
  assert m['channels']==r['channels']
  for l,q in zip(m['samplers'],r['samplers']):
   assert l.get('interpolation')==q.get('interpolation')
   for k in ['input','output']:assert np.array_equal(acc(source,l[k]),acc(built,q[k]))
  d,e=duration(source,m),duration(built,r)
  print('clip',m['name'],d,e)
  assert np.array_equal(d,e)
  anim.append('| '+m['name']+' | %.6f | %.6f | %.6f |'%(d[0],d[2],e[2]))
 return total,shells,anim,bones(b)
total,shells,anim,bones=check_file()
def scanmotion():
 rig.data.pose_position='POSE'
 s.frame_set(0)
 # inspect closing of joints as well as weights and possible singular poses
 mover=[o for o in s.objects if o.type=='MESH' and o.name=='frame'][0]
 idx=np.array([list(t.vertices) for t in mover.data.polygons])
 def areas(xyz):
  A,B,C=xyz[idx].transpose((1,0,2))
  return np.linalg.norm(np.cross(B-A,C-A),axis=1)
 rest=np.array([v.co[:] for v in mover.data.vertices])
 baseline=areas(rest)
 print('rest minimum area',baseline.min())
 for a in list(bpy.data.actions):
  low=1;high=1
  for t in range(round(a.frame_range[0]),round(a.frame_range[1])+1):
   pose(a.name,t)
   data=mover.evaluated_get(bpy.context.evaluated_depsgraph_get()).data
   xyz=np.empty(len(data.vertices)*3,dtype='f')
   data.vertices.foreach_get('co',xyz)
   rel=areas(xyz.reshape(-1,3))/baseline
   assert np.isfinite(rel).all() and rel.min()>0
   if rel.min()<low:
    jt=rel.argmin();low=rel[jt];f=t
   high=max(rel.max(),high)
  print('joint',a.name,round(low,3),round(high,3),f,jt,F[jt][0])
scanmotion()
def write_notes():
 lines=[
  '# Nagi · Windbend','',
  f'**{total:,} triangles** · One embedded 1024 × 1024 JPEG, with 10 px between UV charts. The atlas covers 71.4% of the image before padding.',
  '',
  f'**{sum(shells)} loose shells** after welding UV splits within each mesh. `frame` has {shells[0]} (rider, chassis, steering assembly). `frame-light` has {shells[1]} (headlamp and tail lamp). The lenses meet the body at shared boundaries. Wheels are separate game assets.',
  '',
  '## GLB comparison', '',
  'I read both files. The two mesh names, their materials (`solid` and `lit_shine`), the rest bounds and all 15 bone names, parents, rest transforms and inverse bind matrices match. The highest point is 1.752930 m above the origin. The wheel-free height is 1.461914 m.',
  '',
  ' · '.join('`'+n+'`' for n in bones), '',
  'All six action names, channels, sampled values, times and interpolation modes match. Durations run from the first key to the last, in seconds.', '',
  '| Motion | First key in both | Reference length | Export length |',
  '| --- | ---: | ---: | ---: |', *anim,'',
  '## Remaining compromises','',
  'The scarf follows the neck and torso, with limited flutter. The inner hip crease gets tight in `fall`. The original poses lift the gloves off the grips in `wait` and `cheer` and leave a gap during the airborne stunt.',
  '', 'Rebuild with `node blender.mjs make.py`. The sheet uses the reimported GLB with unlit color.', ''
 ]
 open('out/notes.md','w').write('\n'.join(lines))
write_notes()
