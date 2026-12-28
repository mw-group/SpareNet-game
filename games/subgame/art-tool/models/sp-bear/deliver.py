# Keep the GLB rig and all of its sampled channels in the original basis.
# Replace only geometry, texture and labels, writing fresh binary buffer views.
import copy
dest='out/sp-bear.glb'
def export():
 arm=reset()
 assert set(bones)==set(arm.data.bones.keys())
 assert set(poses)==set(bpy.data.actions.keys())
 for m in list(bpy.data.materials):bpy.data.materials.remove(m,do_unlink=True)
 for m in list(bpy.data.meshes):bpy.data.meshes.remove(m,do_unlink=True)
 coat=bpy.data.images.load(os.path.abspath('tmp/coat.jpg'))
 out=copy.deepcopy(g)
 views=out['bufferViews']
 blocks=[bin0[v['byteOffset']:v['byteOffset']+v['byteLength']] for v in views]
 blocks[out['images'][0]['bufferView']]=open('tmp/coat.jpg','rb').read()
 out['images'][0]['name']='cocoa'
 out['materials'][0]['name']='Cocoa'
 norm=normals(xyz)
 team=(zone=='scarf')|(zone=='pom')
 for k,sel in enumerate([~team,team]):
  mat=bpy.data.materials.new(out['materials'][k]['name']);mat.use_nodes=True
  nt=mat.node_tree;tex=nt.nodes.new('ShaderNodeTexImage');tex.image=coat
  nt.links.new(tex.outputs[0],nt.nodes.get('Principled BSDF').inputs[0])
  idx,rev=np.unique(tr[sel],return_inverse=True)
  rev=rev.reshape(-1,3)
  ob=mob(out['meshes'][k]['name'],xyz[idx],rev,atlasuv[sel],mat)
  ob.parent=arm;mod=ob.modifiers.new('Snowball','ARMATURE');mod.object=arm
  for bi,name in enumerate(bones):
   grp=ob.vertex_groups.new(name=name)
   for j in np.nonzero(wt[idx,bi])[0]:grp.add([int(j)],float(wt[idx[j],bi]),'REPLACE')
  me=ob.data;me.normals_split_custom_set_from_vertices(norm[idx].tolist())
  # Duplicate just the UV seams. Material boundaries share positions and weights.
  vertco=np.empty(3*len(idx),'f');me.vertices.foreach_get('co',vertco)
  uvs=np.empty(len(me.loops)*2,'f');me.uv_layers.active.data.foreach_get('uv',uvs)
  uvs=uvs.reshape(-1,2);uvs[:,1]=1-uvs[:,1]
  values,el=np.unique(np.c_[rev.ravel(),uvs],axis=0,return_inverse=True)
  vi=values[:,0].astype(int);vv=idx[vi]
  joints=np.argsort(-wt[vv],axis=1)[:,:4]
  ws=np.take_along_axis(wt[vv],joints,axis=1)
  joints[ws==0]=0
  prim=out['meshes'][k]['primitives'][0]
  for name,D in [('POSITION',vertco.reshape(-1,3)[vi]@C[:3,:3]),('NORMAL',norm[vv]@C[:3,:3]),('TEXCOORD_0',values[:,1:]),('JOINTS_0',joints),('WEIGHTS_0',ws),('indices',el.ravel())]:
   ac=out['accessors'][prim['indices'] if name=='indices' else prim['attributes'][name]]
   D=D.astype({5121:'u1',5123:'<u2',5126:'<f4'}[ac['componentType']])
   ac['count']=len(D)
   if 'min' in ac:ac['min']=D.min(0).tolist();ac['max']=D.max(0).tolist()
   blocks[ac['bufferView']]=D.tobytes()
  print(ob.name,len(el)//3,mat.name)
 b=bytearray()
 for desc,data in zip(views,blocks):
  desc['byteOffset']=len(b);desc['byteLength']=len(data);b+=data
  b+=bytes(-len(b)%4)
 out['buffers']=[{'byteLength':len(b)}]
 out['asset']['generator']='Blender 5.1 / Cocoa'
 js=json.dumps(out,separators=(',',':')).encode();js+=b' '*(-len(js)%4)
 with open(dest,'wb') as f:
  f.write(struct.pack('<4s4I',b'glTF',2,28+len(js)+len(b),len(js),0x4e4f534a));f.write(js)
  f.write(struct.pack('<II',len(b),0x004e4942));f.write(b)
def islands(t):
 groups={}
 def root(i):
  groups.setdefault(i,i)
  if i!=groups[i]:groups[i]=root(groups[i])
  return groups[i]
 for a,b,c in t:
  groups[root(a)]=root(b);groups[root(b)]=root(c)
 return len(set(root(i) for i in groups))
def validate():
 G,B=glb(dest);R,A=glb('refs/sp-moves.glb')
 assert G['nodes']==R['nodes'] and G['skins']==R['skins']
 assert G['animations']==R['animations']
 def bone_list(o):return [o['nodes'][j]['name'] for j in o['skins'][0]['joints']]
 assert bone_list(R)==bone_list(G)
 assert np.array_equal(acc(G['skins'][0]['inverseBindMatrices'],G,B),acc(R['skins'][0]['inverseBindMatrices'],R,A))
 def durations(o,b):
  times=[]
  for anim in o['animations']:
   t=[acc(v['input'],o,b) for v in anim['samplers']]
   times.append((anim['name'],max(x.max() for x in t)-min(x.min() for x in t)))
  return times
 rows=durations(G,B)
 assert rows==durations(R,A)
 for anim in G['animations']:
  for sampler in anim['samplers']:
   for prop in ('input','output'):
    i=sampler[prop]
    assert np.array_equal(acc(i,G,B),acc(i,R,A))
 tris=[];counts=[];shells=[];allweights={}
 assert len(G['images'])==1 and G['images'][0]['mimeType']=='image/jpeg'
 for mesh in G['meshes']:
  prim=mesh['primitives'][0];attr={k:acc(i,G,B) for k,i in prim['attributes'].items()}
  w=attr['WEIGHTS_0'];j=attr['JOINTS_0']
  assert w.shape[1]==4 and np.allclose(w.sum(1),1.) and (w>=0).all()
  assert not (set(attr)-{'POSITION','NORMAL','TEXCOORD_0','JOINTS_0','WEIGHTS_0'})
  assert np.allclose(np.linalg.norm(attr['NORMAL'],axis=1),1,atol=.0001)
  for p,ji,wi in zip(attr['POSITION'],j,w):
   key=tuple(p);value=(tuple(ji),tuple(wi))
   if key in allweights:assert allweights[key]==value
   allweights[key]=value
  t=attr['POSITION'][acc(prim['indices'],G,B).ravel()].reshape(-1,3,3)
  counts.append(len(t))
  shells.append(islands(np.unique(t.reshape(-1,3),axis=0,return_inverse=True)[1].reshape(-1,3)))
  tris.append(t)
 t=np.concatenate(tris);p,order=np.unique(t.reshape(-1,3),axis=0,return_inverse=True)
 total=islands(order.reshape(-1,3))
 assert sum(counts)<=5500 and total==1 and shells==[1,2]
 assert len(p)==len(xyz) and abs(p[:,1].min())<1e-5
 assert not check(xyz)
 print('verified',len(rows),'actions',len(bones),'bones',sum(counts),'triangles',shells)
 with open('out/notes.md','w') as f:
  f.write(f"""# Cocoa · snowball bear

{sum(counts):,} triangles in two skinned meshes. One embedded 1024 × 1024 JPEG base colour atlas at quality 98, with a 10 px minimum chart gutter. Unlit, four influences at most.

By position, `body` is one connected shell ({counts[0]:,} triangles). `team` has two ({counts[1]:,} triangles), the rolled scarf and the wool bobble. All three meet edge to edge with matching weights. Welding across materials gives one closed surface. No overlapping liner under the clothes. The teal keeper joins the back of the collar. The neutral wool is ready for a team multiplier.

## Motion checks

Read back both GLBs. All {len(bones)} joint names, rest transforms, inverse bind matrices, channels and sampled values match. No missing or extra bones or clips. The timing columns are in seconds.

| Action | sp-moves | sp-bear |
|---|---:|---:|
""")
  for (name,a),(_,b) in zip(durations(R,A),rows):f.write(f'| {name} | {a:.3f} | {b:.3f} |\n')
  f.write('\nMatched joints — '+', '.join(bone_list(G))+'.\n')
  f.write(f'\nRest mesh check found zero intersecting triangle pairs. Across {sum(map(len,poses.values()))} sampled frames the largest estimated overlap between regions was {worst[0]:.2f} mm in `{worst[1]}` at sample {worst[3]+1} ({worst[2].replace(">", " against ")}).\n')
  f.write('\n## Reservations\n\nI still see compression at the wrists and where the chin meets the scarf. The vertex test estimates contact between regions at the sampled frames. It cannot rule out local folding within a region or contact between samples.\n')
export()
validate()
