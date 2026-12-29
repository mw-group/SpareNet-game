from rig import *
import hashlib,io
from collections import Counter
def test():
 hashes=None;records=[]
 for team in ['police','robber']:
  uv=None
  for view in ['w','vm']:
   name=view+'-knife-'+team
   d,v,a=read('out/'+name+'.glb')
   assert len(d['meshes'])==len(d['materials'])==1 and len(d['images'])==3
   assert not any(k in d for k in ('cameras','extensions','extensionsUsed'))
   images=[v(i['bufferView']) for i in d['images']]
   for raw in images:
    assert raw[:2]==bytes([255,216])
    off=raw.index(b'\xff\xc0')
    assert struct.unpack('>HH',raw[off+5:off+9])==(4096,4096)
   h=[hashlib.sha256(i).hexdigest() for i in images]
   if hashes is None:hashes=h
   assert hashes==h
   pr,=d['meshes'][0]['primitives'];attr=pr['attributes']
   assert not ('targets' in pr or 'COLOR_0' in attr)
   verts=a(attr['POSITION']);f=a(pr['indices']).reshape(-1,3)
   n=a(attr['NORMAL']);t=a(attr['TANGENT']);tex=a(attr['TEXCOORD_0'])
   assert np.isfinite(verts).all() and f.max()<len(verts)
   assert tex.min()>0 and tex.max()<1
   assert np.max(abs(np.linalg.norm(n,axis=1)-1))<.0001
   assert np.max(abs(np.linalg.norm(t[:,:3],axis=1)-1))<.0001
   assert np.max(abs((n*t[:,:3]).sum(1)))<.001
   if uv is None:uv=tex[f]
   assert np.array_equal(tex[f],uv)
   assert len(f)<=(7000 if view=='w' else 7500)
   # Weld only exact duplicates (split tangents, UV and smoothing boundaries)
   pos,idx=np.unique(verts,axis=0,return_inverse=True);F=idx.reshape(-1)[f]
   edges=Counter(tuple(sorted((i,j))) for tri in F for i,j in zip(tri,np.roll(tri,-1)))
   assert set(edges.values())=={2}
   parts=list(range(len(pos)))
   def root(i):
    while parts[i]!=i:
     parts[i]=parts[parts[i]];i=parts[i]
    return i
   for i,j in edges:parts[root(i)]=root(j)
   components=len({root(i) for i in range(len(parts))})
   assert components==(1 if team=='police' else 2)
   x,y,z=verts[f].transpose(1,0,2)
   areas=np.linalg.norm(np.cross(y-x,z-x),axis=1)
   assert np.min(areas)>0
   if view=='w':
    assert len(d['nodes'])==1 and 'animations' not in d and 'skins' not in d
    assert abs(verts[:,1].min())<1e-6
   else:
    assert d['nodes'][:49]==nodes and d['skins'][0]['joints']==ref['skins'][0]['joints']
    assert np.array_equal(a(d['skins'][0]['inverseBindMatrices']),ra(0))
    assert len(d['nodes'])==50 and len(d['animations'])==8
    assert set(i['name'] for i in d['animations'])==set(duration)
    assert set(a(attr['JOINTS_0'])[:,0])==({38} if team=='police' else {38,45})
    assert np.all(a(attr['WEIGHTS_0']).sum(1)==1.)
    ready={}
    for animation in d['animations']:
     act=animation['name']
     assert len(animation['channels'])==98
     for ch in animation['channels']:
      node,path=ch['target']['node'],ch['target']['path']
      s=animation['samplers'][ch['sampler']];times=a(s['input'])[:,0];val=a(s['output'])
      assert times[0]==0 and abs(times[-1]-duration[act])<.00001 and np.min(np.diff(times))>0
      assert len(times)==len(val) and np.isfinite(val).all()
      if path=='rotation':
       assert np.max(abs(np.linalg.norm(val,axis=1)-1))<.0001
       assert np.all((val[1:]*val[:-1]).sum(1)>.94)
      if act=='idle':ready[node,path]=val[0]
      for frame in ([0] if act=='away' else [-1] if act=='draw' else [0,-1]):
       r=ready[node,path]
       assert np.allclose(r,val[frame],atol=2e-6) or (path=='rotation' and np.allclose(-r,val[frame],atol=2e-6))
   records.append((name,len(f),components))
   print('PASS',records[-1])
 print('sha256',hashes)
 return records

def imports():
 for name in ('w-knife-police','w-knife-robber','vm-knife-police','vm-knife-robber'):
  bpy.ops.wm.read_factory_settings(use_empty=True)
  bpy.ops.import_scene.gltf(disable_bone_shape=True,filepath=os.path.abspath('out/'+name+'.glb'))
  print('objects',[(o.name,o.type) for o in bpy.data.objects])
  obj,=[o for o in bpy.context.scene.objects if o.type=='MESH']
  assert len(obj.data.polygons) in (6954,6932)
  if name.startswith('vm'):
   rig,=[o for o in bpy.data.objects if o.type=='ARMATURE']
   assert len(rig.data.bones)==49
   print(name,len(rig.data.bones),len(bpy.data.actions))

def notes(rows):
 with open('out/notes.md','w') as f:
  print('# Canyon Station · Knives\n',file=f)
  print('| Model | Triangles | Connected shells | Open length |\n|---|---:|---:|---:|',file=f)
  for name,n,s in rows:
   print('| %s | %s | %d | %s mm |'%(name,format(n,','),s,'297' if 'police' in name else '221.1'),file=f)
  print("""
The fixed blade is one closed surface. The folder has a separate moving blade on part1. Each file has one mesh and the same three embedded 4096 × 4096 JPEGs at quality 95. They carry base color, +Y tangent normals and occlusion, roughness and metallic in RGB order.

Both view models use the carbine’s 49-joint bind pose and eight clips sampled at 60 Hz. The police arms appear only in the sheet. World meshes lie flat, centered at ground level, tips toward Blender −Y.

I sized the handles against the gloves. No earlier knife models were available to check the 5% tolerance. The 2 mm minimum leaves the tips slightly blunt in close profile. The gloved thumb could sit tighter against the narrow folding handle.
""",file=f)
