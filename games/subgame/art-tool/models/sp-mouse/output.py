"""Publish the Blender meshes against the source's unaltered sampled tracks."""
import copy,os
from rig import *
from model import W,N,F,V,lab,weights
def save(objs,arm,inspected=False):
 doc=copy.deepcopy(j)
 assert set(x.name for x in arm.data.bones)=={names[i]for i in j['skins'][0]['joints']}
 # The stock exporter resamples and changes basis twice. Copy animation,
 # nodes and inverse binds losslessly instead and rebuild the binary views.
 doc['asset']={'generator':'Blender 5.1 / Mulberry','version':'2.0'}
 doc['materials'][0]['name']='mulberry'
 doc['materials'][1]['name']='team'
 doc['meshes']=[]
 oldviews=doc['bufferViews'];doc['bufferViews']=[];payload=bytearray()
 def view(block,target=None):
  payload.extend(b'\0'*(-len(payload)%4))
  obj={'buffer':0,'byteOffset':len(payload),'byteLength':len(block)}
  if target:obj.update(target=target)
  doc['bufferViews'].append(obj);payload.extend(block);return len(doc['bufferViews'])-1
 def attr(data,tp,dtype,indices=False,bounds=False):
  a=np.ascontiguousarray(data,dtype)
  obj={'bufferView':view(a.tobytes(),34963 if indices else 34962),'type':tp,'componentType':{'<f4':5126,'<u2':5123,'u1':5121}[dtype],'count':len(a)}
  if bounds:obj.update(min=a.min(0).tolist(),max=a.max(0).tolist())
  doc['accessors'].append(obj);return len(doc['accessors'])-1
 # Preserve source accessor indices for the sampled actions and binds.
 doc['accessors']=doc['accessors'][6:7]+doc['accessors'][13:]
 doc['skins'][0]['inverseBindMatrices']-=6
 for a in doc['animations']:
  for sampler in a['samplers']:
   sampler['input']-=12;sampler['output']-=12
 for a in doc['accessors']:
  bv=oldviews[a['bufferView']];start=bv.get('byteOffset',0)
  a['bufferView']=view(b[start:start+bv['byteLength']])
 doc['images']=[{'name':'Mulberry','mimeType':'image/jpeg','bufferView':view(open('tmp/mulberry.jpg','rb').read())}]
 for mat,(ob,ids,sel) in enumerate(objs):
  me=ob.data
  uv=np.array([tuple(u.uv) for u in me.uv_layers.active.data]);uv[:,1]=1-uv[:,1]
  loops=np.array([l.vertex_index for l in me.loops])
  # UV seam splits are the only duplicates.
  _,first,ix=np.unique(np.column_stack((loops,uv)),axis=0,return_inverse=True,return_index=True)
  ii=loops[first];ind=ids[ii]
  pos=np.array([tuple(v.co)for v in me.vertices])[ii]@axes[:3,:3]
  normal=N[ind]@axes[:3,:3]
  joints=doc['skins'][0]['joints']
  wi=weights[ind][:,joints];ji=np.argsort(-wi,axis=1)[:,:4];ws=np.take_along_axis(wi,ji,axis=1);ji[ws==0]=0
  assert np.allclose(ws.sum(1),1)
  attrs={'POSITION':attr(pos,'VEC3','<f4',bounds=True),'NORMAL':attr(normal,'VEC3','<f4'),'TEXCOORD_0':attr(uv[first],'VEC2','<f4'),'JOINTS_0':attr(ji,'VEC4','u1'),'WEIGHTS_0':attr(ws,'VEC4','<f4')}
  doc['meshes'].append({'name':ob.name,'primitives':[{'attributes':attrs,'indices':attr(ix.ravel(),'SCALAR','<u2',True),'material':mat}]})
 payload.extend(b'\0'*(-len(payload)%4))
 doc['buffers']=[{'byteLength':len(payload)}]
 header=json.dumps(doc,separators=(',',':')).encode()
 header+=b' '*(-len(header)%4)
 path='out/sp-mouse.glb'
 with open(path,'wb') as f:
  f.write(struct.pack('<4sIII4s',b'glTF',2,28+len(header)+len(payload),len(header),b'JSON'));f.write(header)
  f.write(struct.pack('<I4s',len(payload),b'BIN\0'));f.write(payload)
 validate(path,inspected)
def validate(path,inspected):
 # Re-read both GLBs. Compare times and complete sample data, not only metadata.
 src,_,ref=readglb('refs/sp-moves.glb');res,blob,out=readglb(path)
 def bones(d):return [d['nodes'][i]['name']for i in d['skins'][0]['joints']]
 def lengths(d,g):
  return {a['name']:max(float(g(s['input']).max()) for s in a['samplers']) for a in d['animations']}
 a=lengths(src,ref);b=lengths(res,out)
 assert a==b and bones(src)==bones(res) and res['nodes']==src['nodes']
 assert np.array_equal(ref(src['skins'][0]['inverseBindMatrices']),out(res['skins'][0]['inverseBindMatrices']))
 for x,y in zip(src['animations'],res['animations']):
  assert x['channels']==y['channels']
  for p,q in zip(x['samplers'],y['samplers']):
   for k in ['input','output']:assert np.array_equal(ref(p[k]),out(q[k]))
 tri=0;shells=[]
 from collections import Counter
 edges=Counter()
 for m in res['meshes']:
  p=m['primitives'][0];t=p['attributes']
  pos=out(t['POSITION']);uv=out(t['TEXCOORD_0']);normals=out(t['NORMAL']);w=out(t['WEIGHTS_0'])
  assert uv.min()>0 and uv.max()<1 and np.allclose(w.sum(1),1) and np.allclose(np.linalg.norm(normals,axis=1),1)
  tris=out(p['indices']).reshape(-1,3);tri+=len(tris)
  ps=[tuple(v) for v in pos];sets={k:{k} for k in ps}
  for f in tris:
   for a1,b1 in zip(f,[f[1],f[2],f[0]]):
    i,k=ps[a1],ps[b1];edges[i,k]+=1
    if sets[i] is sets[k]:continue
    u,v=sorted([sets[i],sets[k]],key=len);v.update(u)
    for member in u:sets[member]=v
  shells.append(len(set(map(id,sets.values()))))
 assert all(n==1 and edges[y,x]==1 for (x,y),n in edges.items())
 assert shells==[1,2] and tri<=5500
 print('verified',tri,shells,len(a),len(bones(res)),sum(round(t*30)+1 for t in a.values()))
 estimate=''
 if inspected:
  peak=max((v[0],k,v[1]) for file in ['depth','local'] for k,table in json.load(open('tmp/'+file+'.json')).items() for v in table.values())
  estimate=' The largest estimated overlap in 876 sampled frames was %.1f mm in `%s` at sample %d (counting from zero). The vertex checks can miss contacts between vertices or frames.'%peak
 with open('out/notes.md','w') as f:
  f.write('''# Mulberry · snowball mouse

- %d triangles across `body` and `team`. One 1024 × 1024 JPEG base color is shared by both unlit materials. The scarf and pom are neutral for runtime tinting. The UVs use about 78%% of the image.
- Three loose shells after welding UV seams within each mesh. One in `body` and two in `team`. The body continues up the embroidered keeper at the nape. The scarf and pom form the two team pieces. The shared borders use identical positions and weights. Welding both meshes together gives one closed shell with no internal caps.
- The skull reaches 1.20 m. The ears reach %.3f m. Blender faces −Y and the GLB uses Y up.
- No intersecting triangles at rest.%s
- The shoulders still pinch during the fastest throw, and the feet lose a little volume in high kicks.

## Rig comparison

Re-read both GLBs. All %d bone names, the rest transforms, hierarchy and inverse binds match. All %d action names and durations match. Every sampled channel and value is identical at 30 fps.

| Action | Reference (s) | Mouse (s) | Samples |
|---|---:|---:|---:|
'''%(tri,V[:,2].max(),estimate,len(bones(res)),len(a)))
  for k,t in a.items():f.write('| %s | %.3f | %.3f | %d |\n'%(k,t,b[k],round(30*t)+1))
  f.write('\nMatching bones are '+', '.join('`'+k+'`' for k in bones(res))+'.\n')
