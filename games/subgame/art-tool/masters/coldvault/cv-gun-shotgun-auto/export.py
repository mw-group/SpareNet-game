from action import *
import os,form
def write_glb(view,moves):
 which='view' if view else 'world'
 meshdata=np.load('tmp/'+which+'.npz')
 records=form.build(1 if view else 0)
 out='vm-shotgun-auto' if view else 'w-shotgun-auto'
 doc={'asset':{'version':'2.0','generator':'Canyon | Blender 5.1'},'scene':0,'scenes':[{'nodes':[]}],'nodes':[],'meshes':[],'bufferViews':[],'accessors':[],'images':[],'textures':[]}
 data=bytearray()
 def block(raw):
  doc['bufferViews'].append({'buffer':0,'byteOffset':len(data),'byteLength':len(raw)})
  data.extend(raw);data.extend(bytes((-len(data))%4));return len(doc['bufferViews'])-1
 def acc(v,k='f',bounds=False):
  a=np.ascontiguousarray(v,dtype=k);a=a.reshape((len(a),-1))
  d={'bufferView':block(a.tobytes()),'count':len(a),'type':{1:'SCALAR',2:'VEC2',3:'VEC3',4:'VEC4',16:'MAT4'}[a.shape[1]],'componentType':{'f':5126,'H':5123,'B':5121,'I':5125}[k]}
  if bounds:d.update(min=a.min(0).tolist(),max=a.max(0).tolist())
  assert np.isfinite(a).all()
  doc['accessors'].append(d);return len(doc['accessors'])-1
 roots=doc['scenes'][0]['nodes']
 if view:
  doc['nodes']=deepcopy(nodes);roots.append(0)
  doc['skins']=deepcopy(B['skins']);doc['skins'][0]['inverseBindMatrices']=acc(C(0))
  doc['animations']=[]
  for n,keys in moves.items():
   a={'name':n,'channels':[],'samplers':[]}
   times=acc(np.arange(len(keys))/30,bounds=True)
   for joint in range(49):
    mat=[k[joint] for k in keys]
    Q=np.array([list(m.to_quaternion().normalized()) for m in mat])[:,[1,2,3,0]]
    for i in range(1,len(Q)):
     if Q[i]@Q[i-1]<0:Q[i]*=-1
    for prop,value in [('translation',[list(m.translation) for m in mat]),('rotation',Q)]:
     a['channels'].append({'sampler':len(a['samplers']),'target':{'node':joint,'path':prop}})
     a['samplers'].append({'input':times,'output':acc(value),'interpolation':'LINEAR'})
   doc['animations'].append(a)
 doc['materials']=[{'name':'Black oxide','pbrMetallicRoughness':{'baseColorTexture':{'index':0},'metallicRoughnessTexture':{'index':2}},'normalTexture':{'index':1},'occlusionTexture':{'index':2}}]
 for i,k in enumerate(['albedo','normal','orm']):
  raw=open('tmp/'+k+'.jpg','rb').read()
  doc['images'].append({'name':k,'mimeType':'image/jpeg','bufferView':block(raw)})
  doc['textures'].append({'source':i})
 tr=0
 for name in meshdata.files if view else ['world']:
  x=meshdata[name] if view else np.concatenate([meshdata[k] for k in meshdata.files])
  v,index=np.unique(x,return_inverse=True,axis=0)
  index=index.ravel();tr+=len(index)//3
  axis=np.array(L if view else D.to_3x3()).T
  pos,join=np.unique(v[:,:3],axis=0,return_inverse=True)
  pos=((pos@axis)*.001+(np.array(P) if view else 0))[join.ravel()]
  attr={'POSITION':acc(pos,bounds=True),'NORMAL':acc(v[:,3:6]@axis),'TEXCOORD_0':acc(np.column_stack([v[:,6],1-v[:,7]])),'TANGENT':acc(np.column_stack([v[:,8:11]@axis,-v[:,11]]))}
  node={'mesh':len(doc['meshes']),'name':('gun-'+name if view else out)}
  if view:
   j=np.zeros((len(v),4));j[:,0]=records[name]['joint']
   attr['JOINTS_0']=acc(j,'B');j[:,0]=1;attr['WEIGHTS_0']=acc(j);node['skin']=0
  roots.append(len(doc['nodes']));doc['nodes'].append(node)
  doc['meshes'].append({'name':node['name'],'primitives':[{'attributes':attr,'indices':acc(index,'H' if len(v)<65536 else 'I'),'material':0}]})
 doc['buffers']=[{'byteLength':len(data)}];js=json.dumps(doc,separators=(',',':')).encode()
 js+=b' '*((-len(js))%4)
 with open('out/'+out+'.glb','wb') as f:
  f.write(struct.pack('<4sIIII',b'glTF',2,len(js)+len(data)+28,len(js),0x4E4F534A));f.write(js);f.write(struct.pack('<II',len(data),0x004E4942));f.write(data)
 print(out,tr,'tri',len(meshdata.files),'shells')
def generate():
 actions=all_actions();write_glb(True,actions);write_glb(False,actions)
